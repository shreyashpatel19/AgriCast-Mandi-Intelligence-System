import argparse
from src.data_pipeline import run_pipeline

def main():
    parser = argparse.ArgumentParser(description="Build AgriCast cleaned mandi dataset.")
    parser.add_argument("--rebuild", action="store_true", help="Rebuild local extraction and cleaning stages.")
    parser.add_argument("--rebuild-all", action="store_true", help="Rebuild all stages, including MP extraction.")
    args = parser.parse_args()
    run_pipeline(force=args.rebuild or args.rebuild_all, force_all=args.rebuild_all)

if __name__ == "__main__":
    main()
