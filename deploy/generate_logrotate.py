
import argparse
import getpass
import grp
import os
from pathlib import Path


def generate_logrotate_config(
    log_path: Path | None = None,
    user: str | None = None,
    group: str | None = None,
) -> Path:
    project_dir = Path(__file__).resolve().parent.parent

    template_path = (
        project_dir / "deploy" / "logrotate.conf.template"
    )

    output_path = project_dir / "deploy" / "logrotate.conf"

    if log_path is None:
        log_path = project_dir / "logs" / "pms.log"

    log_path = log_path.expanduser().resolve()

    if user is None:
        user = getpass.getuser()

    if group is None:
        group = grp.getgrgid(os.getgid()).gr_name

    template = template_path.read_text(encoding="utf-8")

    config = (
        template
        .replace("{{PMS_LOG_PATH}}", str(log_path))
        .replace("{{PMS_USER}}", user)
        .replace("{{PMS_GROUP}}", group)
    )

    output_path.write_text(config, encoding="utf-8")

    return output_path


def main():
    parser = argparse.ArgumentParser(
        description="Generate PMS logrotate configuration"
    )

    parser.add_argument(
        "--log-path",
        type=Path,
        help="Absolute path to the PMS log file",
    )

    parser.add_argument(
        "--user",
        help="Linux user running PMS",
    )

    parser.add_argument(
        "--group",
        help="Linux group running PMS",
    )

    args = parser.parse_args()

    output_path = generate_logrotate_config(
        log_path=args.log_path,
        user=args.user,
        group=args.group,
    )

    print(f"Configuration generated: {output_path}")


if __name__ == "__main__":
    main()
