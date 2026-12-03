"""Strict, database-independent parser and semantic validator for VectorLayers v1.

Requires PyYAML. No database connections, SQL generation, or filesystem writes.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
from typing import Any
import yaml

IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
RELATION = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*\.[A-Za-z_][A-Za-z0-9_]*$")
OPS = {'eq', 'ne', 'in', 'not_in', 'is_null', 'is_not_null', 'lt', 'lte', 'gt', 'gte'}
GEOMETRY = {'point', 'line', 'polygon'}
TRANSFORMS = {'original', 'point_on_surface', 'line_interpolate_midpoint'}

@dataclass(frozen=True)
class Diagnostic:
    path: str
    message: str
    line: int | None = None
    column: int | None = None
    severity: str = 'ERROR'
    def __str__(self) -> str:
        pos = f' (line {self.line}, column {self.column})' if self.line else ''
        return f'{self.severity} {self.path}{pos}: {self.message}'

@dataclass
class ValidationResult:
    document: dict[str, Any] | None
    diagnostics: list[Diagnostic]
    @property
    def valid(self) -> bool:
        return self.document is not None and not any(x.severity == 'ERROR' for x in self.diagnostics)

class _MarkedLoader(yaml.SafeLoader):
    pass

def _mapping(loader, node):
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node)
        if not isinstance(key, (str, int, bool, float)):
            raise yaml.constructor.ConstructorError(None, None, 'Unsupported mapping key', key_node.start_mark)
        if key in result:
            raise yaml.constructor.ConstructorError(None, None, f'Duplicate mapping key: {key}', key_node.start_mark)
        result[key] = loader.construct_object(value_node)
    return result

_MarkedLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _mapping)

class _Validator:
    def __init__(self):
        self.errors: list[Diagnostic] = []
    def err(self, path, message):
        self.errors.append(Diagnostic(path, message))
    def mapping(self, obj, path, required=(), allowed=()):
        if not isinstance(obj, dict):
            self.err(path, 'Expected mapping')
            return False
        for field in required:
            if field not in obj:
                self.err(f'{path}.{field}', 'Missing required key')
        for field in obj:
            if field not in set(required) | set(allowed):
                self.err(f'{path}.{field}', 'Unknown key')
        return True
    def string(self, value, path, kind='nonempty'):
        if not isinstance(value, str) or not value.strip():
            self.err(path, 'Expected nonempty string')
        elif kind == 'identifier' and not IDENT.fullmatch(value):
            self.err(path, 'Expected SQL identifier')
        elif kind == 'relation' and not RELATION.fullmatch(value):
            self.err(path, 'Expected schema-qualified relation name')
    def boolean(self, value, path):
        if not isinstance(value, bool):
            self.err(path, 'Expected boolean')
    def integer(self, value, path, lo=None, hi=None):
        if type(value) is not int or (lo is not None and value < lo) or (hi is not None and value > hi):
            self.err(path, f'Expected integer in range {lo}..{hi}')
    def enum(self, value, path, options):
        if value not in options if isinstance(value, (str, int, bool, type(None))) else True:
            self.err(path, 'Expected one of: ' + ', '.join(map(str, sorted(options))))
    def sequence(self, value, path, nonempty=True):
        if not isinstance(value, list) or (nonempty and not value):
            self.err(path, 'Expected ' + ('nonempty ' if nonempty else '') + 'list')
            return []
        return value
    def ref(self, value, path, catalog):
        if not isinstance(value, str) or value not in catalog:
            self.err(path, f'Unknown field reference: {value!r}')
    def filters(self, obj, path, catalog=None):
        if not isinstance(obj, dict):
            self.err(path, 'Expected filter mapping'); return
        keys = set(obj)
        if len(keys) == 1 and next(iter(keys)) in {'all', 'any', 'not'}:
            op = next(iter(keys)); children = obj[op]
            if op == 'not':
                self.filters(children, path+'.not', catalog)
            else:
                for i, child in enumerate(self.sequence(children, path+'.'+op)):
                    self.filters(child, f'{path}.{op}[{i}]', catalog)
            return
        if not self.mapping(obj, path, ('field', 'op'), ('value', 'values')): return
        self.string(obj.get('field'), path+'.field', 'identifier')
        op = obj.get('op')
        self.enum(op, path+'.op', OPS)
        if catalog is not None and isinstance(obj.get('field'), str):
            self.ref(obj['field'], path+'.field', catalog)
        if op in {'in', 'not_in'}:
            self.sequence(obj.get('values'), path+'.values')
            if 'value' in obj: self.err(path+'.value', 'Not permitted for set operator')
        elif op in {'is_null', 'is_not_null'}:
            if 'value' in obj or 'values' in obj: self.err(path, 'Null operators accept no values')
        else:
            if 'value' not in obj or obj['value'] is None:
                self.err(path+'.value', 'Required scalar value')
            elif isinstance(obj['value'], (dict, list)):
                self.err(path+'.value', 'Expected scalar')
            if 'values' in obj: self.err(path+'.values', 'Unexpected values list')
    def expression(self, obj, path, branches):
        if not isinstance(obj, dict): self.err(path, 'Expected expression mapping'); return
        keys = set(obj)
        if keys == {'column'}:
            self.string(obj['column'], path+'.column', 'identifier')
        elif keys == {'tag'}:
            self.string(obj['tag'], path+'.tag')
            for alias, branch in branches.items():
                if 'tag_store' not in branch:
                    self.err(path, f'Tag lookup requires tag_store for branch {alias}')
        elif keys == {'operation'} and obj['operation'] == 'eligible_name':
            pass
        elif keys == {'constant'}:
            if isinstance(obj['constant'], (dict, list)):
                self.err(path+'.constant', 'Expected scalar')
        elif keys == {'per_branch'}:
            if not isinstance(obj['per_branch'], dict): self.err(path+'.per_branch', 'Expected mapping'); return
            for alias, expr in obj['per_branch'].items():
                if alias not in branches: self.err(path+'.per_branch.'+str(alias), 'Unknown branch')
                else: self.expression(expr, path+'.per_branch.'+str(alias), {alias: branches[alias]})
        else:
            self.err(path, 'Unsupported field expression (column, tag, eligible_name, constant, per_branch)')
    def validate(self, doc):
        if not self.mapping(doc, '$', ('config_type', 'schema_version', 'layers'), ('defaults',)): return
        if doc.get('config_type') != 'VectorLayers': self.err('$.config_type', 'Must be VectorLayers')
        if type(doc.get('schema_version')) is not int or doc.get('schema_version') != 1:
            self.err('$.schema_version', 'Only version 1 is supported')
        defaults = doc.get('defaults', {})
        if self.mapping(defaults, '$.defaults', (), ('view_schema','martin_schema','source_srid')):
            for key in ('view_schema','martin_schema'):
                if key in defaults: self.string(defaults[key], '$.defaults.'+key, 'identifier')
            if 'source_srid' in defaults: self.integer(defaults['source_srid'], '$.defaults.source_srid', 1)
        layer_names, view_names, fn_names = set(), set(), set()
        for i, layer in enumerate(self.sequence(doc.get('layers'), '$.layers')):
            path = f'$.layers[{i}]'
            if not self.mapping(layer, path, ('name','sources','eligibility','geometry','fields','view','martin_wrapper','martin','extraction','publication')): continue
            name = layer.get('name')
            self.string(name, path+'.name', 'identifier')
            if name in layer_names: self.err(path+'.name', 'Duplicate layer name')
            layer_names.add(name)
            sources = layer.get('sources')
            branches = {}
            if self.mapping(sources, path+'.sources', ('combine','branches')):
                self.enum(sources.get('combine'), path+'.sources.combine', {'union_all'})
                for j, branch in enumerate(self.sequence(sources.get('branches'), path+'.sources.branches')):
                    bp = f'{path}.sources.branches[{j}]'
                    if not self.mapping(branch,bp,('alias','relation','geometry_column','geometry_type'),('where','tag_store')): continue
                    alias = branch.get('alias')
                    self.string(alias, bp+'.alias', 'identifier')
                    if alias in branches: self.err(bp+'.alias', 'Duplicate branch alias')
                    branches[alias] = branch
                    for key in ('relation','geometry_column'):
                        self.string(branch.get(key), bp+'.'+key, 'relation' if key == 'relation' else 'identifier')
                    self.enum(branch.get('geometry_type'), bp+'.geometry_type', GEOMETRY)
                    if 'where' in branch: self.filters(branch['where'], bp+'.where')
                    if 'tag_store' in branch:
                        tag = branch['tag_store']
                        if self.mapping(tag,bp+'.tag_store',('column','type')):
                            self.string(tag.get('column'),bp+'.tag_store.column','identifier')
                            self.enum(tag.get('type'),bp+'.tag_store.type',{'hstore'})
            elig = layer.get('eligibility')
            if self.mapping(elig,path+'.eligibility',('require_name','name_candidates','trim_whitespace')):
                self.boolean(elig.get('require_name'),path+'.eligibility.require_name')
                self.boolean(elig.get('trim_whitespace'),path+'.eligibility.trim_whitespace')
                for k,cand in enumerate(self.sequence(elig.get('name_candidates'),path+'.eligibility.name_candidates', bool(elig.get('require_name')))):
                    cp=f'{path}.eligibility.name_candidates[{k}]'
                    if not isinstance(cand,dict) or len(cand)!=1 or not set(cand).issubset({'column','tag'}): self.err(cp,'Expected exactly one of column, tag'); continue
                    for key,val in cand.items():
                        self.string(val,cp+'.'+key,'identifier' if key=='column' else 'nonempty')
                        if key=='tag':
                            for alias,b in branches.items():
                                if 'tag_store' not in b: self.err(cp,f'Branch {alias} lacks tag_store')
            geo=layer.get('geometry')
            if self.mapping(geo,path+'.geometry',('original','map','spatial_filter','coordinates')):
                self.string(geo.get('original'),path+'.geometry.original','identifier')
                self.enum(geo.get('spatial_filter'),path+'.geometry.spatial_filter',{'original','map'})
                self.enum(geo.get('coordinates'),path+'.geometry.coordinates',{'original','map'})
                mp=geo.get('map')
                if self.mapping(mp,path+'.geometry.map',('per_branch',)):
                    x=mp.get('per_branch')
                    if not isinstance(x,dict): self.err(path+'.geometry.map.per_branch','Expected mapping'); x={}
                    for alias in branches:
                        if alias not in x: self.err(path+'.geometry.map.per_branch.'+str(alias),'Missing branch transform')
                    for alias,transform in x.items():
                        if alias not in branches: self.err(path+'.geometry.map.per_branch.'+str(alias),'Unknown branch')
                        self.enum(transform,path+'.geometry.map.per_branch.'+str(alias),TRANSFORMS)
                        if transform == 'point_on_surface' and alias in branches and branches[alias]['geometry_type'] != 'polygon':
                            self.err(path+'.geometry.map.per_branch.'+str(alias),'point_on_surface requires polygon')
                        if transform == 'line_interpolate_midpoint' and alias in branches and branches[alias]['geometry_type'] != 'line':
                            self.err(path+'.geometry.map.per_branch.'+str(alias),'line_interpolate_midpoint requires line')
            field_names = set()
            for j,field in enumerate(self.sequence(layer.get('fields'),path+'.fields')):
                fp=f'{path}.fields[{j}]'
                if not self.mapping(field,fp,('name','value')): continue
                fn=field.get('name'); self.string(fn,fp+'.name')
                if fn in field_names: self.err(fp+'.name','Duplicate field name')
                field_names.add(fn)
                self.expression(field.get('value'),fp+'.value',branches)
                if isinstance(field.get('value'),dict) and field['value'].get('operation') == 'eligible_name' and not isinstance(elig,dict):
                    self.err(fp+'.value','eligible_name requires eligibility definition')
            view=layer.get('view')
            if self.mapping(view,path+'.view',('relation',)):
                rel=view.get('relation'); self.string(rel,path+'.view.relation','relation')
                if rel in view_names: self.err(path+'.view.relation','Duplicate generated view')
                view_names.add(rel)
            wrapper=layer.get('martin_wrapper')
            if self.mapping(wrapper,path+'.martin_wrapper',('generator','interface')):
                if wrapper.get('generator')!='generate_martin_sql' or wrapper.get('interface')!='fixed':
                    self.err(path+'.martin_wrapper','Unsupported read-only wrapper contract')
            martin=layer.get('martin')
            if self.mapping(martin,path+'.martin',('function','layer_name','geometry','output_fields','mvt_feature_id','tile','order_by','filter')):
                fn=martin.get('function'); self.string(fn,path+'.martin.function','relation')
                if fn in fn_names: self.err(path+'.martin.function','Duplicate Martin function')
                fn_names.add(fn)
                self.string(martin.get('layer_name'),path+'.martin.layer_name')
                self.enum(martin.get('geometry'),path+'.martin.geometry',{'map','original'})
                for j,f in enumerate(self.sequence(martin.get('output_fields'),path+'.martin.output_fields')):
                    self.ref(f,f'{path}.martin.output_fields[{j}]',field_names)
                fid=martin.get('mvt_feature_id')
                if self.mapping(fid,path+'.martin.mvt_feature_id',('operation',),('field',)):
                    self.enum(fid.get('operation'),path+'.martin.mvt_feature_id.operation',{'none','direct','abs'})
                    if fid.get('operation') in ('direct','abs'): self.ref(fid.get('field'),path+'.martin.mvt_feature_id.field',field_names)
                    elif 'field' in fid: self.err(path+'.martin.mvt_feature_id.field','Not allowed for operation none')
                tile=martin.get('tile')
                if self.mapping(tile,path+'.martin.tile',('extent','buffer','clip')):
                    self.integer(tile.get('extent'),path+'.martin.tile.extent',1)
                    self.integer(tile.get('buffer'),path+'.martin.tile.buffer',0)
                    self.boolean(tile.get('clip'),path+'.martin.tile.clip')
                for j,sort in enumerate(self.sequence(martin.get('order_by'),path+'.martin.order_by',False)):
                    sp=f'{path}.martin.order_by[{j}]'
                    if self.mapping(sort,sp,('field','direction')):
                        self.ref(sort.get('field'),sp+'.field',field_names)
                        self.enum(sort.get('direction'),sp+'.direction',{'asc','desc'})
                filt=martin.get('filter')
                if self.mapping(filt,path+'.martin.filter',('mode','unmatched','rules')):
                    self.enum(filt.get('mode'),path+'.martin.filter.mode',{'ordered_nonoverlapping'})
                    self.enum(filt.get('unmatched'),path+'.martin.filter.unmatched',{'exclude','include'})
                    intervals=[]
                    for j,rule in enumerate(self.sequence(filt.get('rules'),path+'.martin.filter.rules',False)):
                        rp=f'{path}.martin.filter.rules[{j}]'
                        if not self.mapping(rule,rp,('zoom','predicate')): continue
                        zoom=rule.get('zoom')
                        if self.mapping(zoom,rp+'.zoom',('min','max')):
                            lo=zoom.get('min'); hi=zoom.get('max')
                            self.integer(lo,rp+'.zoom.min',0)
                            if hi is not None: self.integer(hi,rp+'.zoom.max',0)
                            if type(lo) is int and (hi is None or type(hi) is int):
                                if hi is not None and hi<lo: self.err(rp+'.zoom','max is less than min')
                                else: intervals.append((lo,hi,j))
                        self.filters(rule.get('predicate'),rp+'.predicate',field_names)
                    for a,(lo,hi,j) in enumerate(intervals):
                        for lo2,hi2,k in intervals[a+1:]:
                            if (hi is None or lo2<=hi) and (hi2 is None or lo<=hi2):
                                self.err(f'{path}.martin.filter.rules[{k}].zoom',f'Overlaps rule {j}')
            ext=layer.get('extraction')
            if self.mapping(ext,path+'.extraction',('profiles',)):
                profiles=ext.get('profiles')
                if not isinstance(profiles,dict) or not profiles: self.err(path+'.extraction.profiles','Expected nonempty mapping')
                else:
                    for pname,profile in profiles.items():
                        pp=f'{path}.extraction.profiles.{pname}'; self.string(pname,pp,'identifier')
                        if self.mapping(profile,pp,('output_fields',),('tag_fields',)):
                            for j,f in enumerate(self.sequence(profile.get('output_fields'),pp+'.output_fields')):
                                self.ref(f,f'{pp}.output_fields[{j}]',field_names)
                            tags=profile.get('tag_fields',[])
                            for j,tag in enumerate(self.sequence(tags,pp+'.tag_fields',False)):
                                self.string(tag,f'{pp}.tag_fields[{j}]')
                                if tag in field_names and tag in profile.get('output_fields',[]):
                                    self.err(f'{pp}.tag_fields[{j}]','Conflicts with output_fields')
                                if tag in {'prominence','rank','article_length','name_score','category_score','relief_p25'}:
                                    self.err(f'{pp}.tag_fields[{j}]','Downstream-owned attribute cannot be extracted')
                            if tags and not all('tag_store' in b for b in branches.values()):
                                self.err(pp+'.tag_fields','Every source branch must expose tags')
                            if tags and 'tags' not in field_names:
                                self.err(pp+'.tag_fields','View must include a tags field')
            pub=layer.get('publication')
            if self.mapping(pub,path+'.publication',('view','martin')):
                self.boolean(pub.get('view'),path+'.publication.view')
                self.boolean(pub.get('martin'),path+'.publication.martin')

def validate_document(document: Any) -> ValidationResult:
    validator=_Validator(); validator.validate(document)
    return ValidationResult(document if isinstance(document,dict) else None, validator.errors)

def load_config(path: str | Path) -> ValidationResult:
    path=Path(path)
    try:
        data=yaml.load(path.read_text(encoding='utf-8'), Loader=_MarkedLoader)
    except (OSError, UnicodeError, yaml.YAMLError) as exc:
        mark=getattr(exc,'problem_mark',None)
        return ValidationResult(None,[Diagnostic(str(path),str(exc),mark.line+1 if mark else None,mark.column+1 if mark else None)])
    return validate_document(data)

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description='Validate VectorLayers v1 YAML (offline, read-only)')
    parser.add_argument('configs',nargs='+',type=Path)
    args=parser.parse_args()
    bad=False
    for path in args.configs:
        result=load_config(path)
        for diag in result.diagnostics: print(f'{path}: {diag}')
        print(f'{path}: {"PASS" if result.valid else "FAIL"}')
        bad |= not result.valid
    raise SystemExit(1 if bad else 0)
