def main():
    print("Starting CHEQ Proof-of-Value pipeline...\n")

    from backend.fetch_csv import main as fetch
    from backend.detect_bots import main as detect
    from backend.remediate_bots import remediate

    fetch()
    detect()
    remediate()

    print("\nPipeline completed successfully.")


if __name__ == "__main__":
    main()
