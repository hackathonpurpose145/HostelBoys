"""Download and cache OpenStreetMap geographic features."""

from modules.data_sources.openstreetmap import download_features


def main():
    print(download_features())


if __name__ == "__main__":
    main()
