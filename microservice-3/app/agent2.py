"""Compatibility entrypoint: deploy either main.py or agent2.py."""

try:
    from main import app, invoke
except ModuleNotFoundError:  # when imported as package `app.agent2`
    from app.main import app, invoke


if __name__ == "__main__":
    app.run()
