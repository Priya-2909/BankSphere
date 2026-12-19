
from pathlib import Path


class PropertyUtil:

    @staticmethod
    def getPropertyString():
        settings_path = (
            Path(__file__).resolve().parent.parent
            / "settings.properties"
        )

        properties = {}

        with settings_path.open("r", encoding="utf-8") as file:
            for line in file:
                line = line.strip()

                if not line or line.startswith("#"):
                    continue

                key, separator, value = line.partition("=")

                if not separator:
                    raise ValueError(f"Invalid setting: {line}")

                properties[key.strip()] = value.strip()

        required = ("hostname", "database")
        missing = [
            key for key in required
            if not properties.get(key)
        ]

        if missing:
            raise ValueError(f"Missing settings: {', '.join(missing)}")

        return (
            "DRIVER={ODBC Driver 18 for SQL Server};"
            f"SERVER={properties['hostname']};"
            f"DATABASE={properties['database']};"
            "Trusted_Connection=yes;"
            "Encrypt=yes;"
            "TrustServerCertificate=yes;"
        )
