from pathlib import Path
from GeoVectorTools.wiki_cache_repository import WikiCacheRepository

def main():
    path = Path("data/databases/US_wikipedia.sqlite")
    print(f"test {path}")

    with WikiCacheRepository.open_existing(path, readonly=True) as cache:
        print("counting")
        print(cache.counts())
        print("find Q107222835")

        sphinx = cache.get_wikidata("Q107222835")
        print(sphinx)

        print("Wikipedia-linked QIDs:",
              len(cache.wikipedia_linked_qids()))

        print("Distinct P31 classes:",
              len(cache.wikidata_instance_of_qids()))


if __name__ == "__main__":
    raise SystemExit(main())
