import argparse

from . import create_app


def main() -> None:
    parser = argparse.ArgumentParser(prog="english-buddy")
    parser.add_argument("--port", type=int, default=5001)
    parser.add_argument(
        "--debug", action="store_true", help="tự reload khi sửa code (dev)"
    )
    args = parser.parse_args()

    app = create_app()
    app.run(host="127.0.0.1", port=args.port, debug=args.debug)


if __name__ == "__main__":
    main()
