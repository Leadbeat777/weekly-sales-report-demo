from __future__ import annotations

import argparse


def draft_follow_up(name: str, company: str, context: str, next_step: str) -> str:
    """Create a concise follow-up email using details supplied by the user."""
    return (
        f"Subject: Following up\n\n"
        f"Hi {name},\n\n"
        f"I'm following up about {context} at {company}. "
        f"{next_step}\n\n"
        "Please let me know if you have any questions.\n\n"
        "Best,\n"
        "[Your name]"
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Draft a client follow-up email from details you provide."
    )
    parser.add_argument("--name", required=True, help="Client's first name")
    parser.add_argument("--company", required=True, help="Client's company")
    parser.add_argument("--context", required=True, help="What you are following up about")
    parser.add_argument("--next-step", required=True, help="The requested next step")
    args = parser.parse_args()

    print(draft_follow_up(args.name, args.company, args.context, args.next_step))


if __name__ == "__main__":
    main()
