import logging.config
from pathlib import Path

import structlog
import structlog.stdlib


def configure_logging():

    base_dir = Path(__file__).resolve().parent.parent
    log_dir = base_dir / "logs"

    log_dir.mkdir(parents=True, exist_ok=True)

    logging.config.dictConfig(
        {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "json": {
                    "()": structlog.stdlib.ProcessorFormatter,
                    "foreign_pre_chain": [
                        structlog.stdlib.add_log_level,
                        structlog.processors.TimeStamper(
                            fmt="%Y-%m-%dT%H:%M:%SZ",
                            utc=True,
                        ),
                    ],
                    "processors": [
                        structlog.stdlib.ProcessorFormatter.remove_processors_meta,
                        structlog.processors.JSONRenderer(),
                    ],
                },
            },
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "formatter": "json",
                },
                "file": {
                    "class": "logging.handlers.WatchedFileHandler",
                    "filename": str(log_dir / "pms.log"),
                    "formatter": "json",
                    "encoding": "utf-8",
                },
            },
            "loggers": {
                "django.server": {
                    "level": "WARNING",
                    "propagate": True,
                },
            },
            
            "root": {
                "handlers": ["console", "file"],
                "level": "INFO",
            },
        }
    )

    structlog.configure(
        processors=[
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(
                fmt="%Y-%m-%dT%H:%M:%SZ",
                utc=True,
            ),
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
    )
