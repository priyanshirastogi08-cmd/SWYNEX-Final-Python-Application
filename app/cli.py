import argparse
import sys
import httpx


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="CLI client for Task & Habit Tracker API.")
    parser.add_argument(
        "--base-url",
        default="http://127.0.0.1:8000",
        help="FastAPI server base URL (default: http://127.0.0.1:8000).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    add_p = sub.add_parser("add", help="Create a task or habit.")
    add_p.add_argument("--title", required=True)
    add_p.add_argument("--type", choices=["task", "habit"], default="task")
    add_p.add_argument("--priority", choices=["low", "medium", "high"], default="medium")
    add_p.add_argument("--notes", default=None)

    list_p = sub.add_parser("list", help="List tasks/habits with optional filters.")
    list_p.add_argument("--status", choices=["pending", "completed", "archived"], default=None)
    list_p.add_argument("--priority", choices=["low", "medium", "high"], default=None)
    list_p.add_argument("--type", choices=["task", "habit"], default=None)

    done_p = sub.add_parser("complete", help="Mark an item as completed.")
    done_p.add_argument("--id", type=int, required=True)

    del_p = sub.add_parser("delete", help="Delete an item by ID.")
    del_p.add_argument("--id", type=int, required=True)

    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        with httpx.Client(base_url=args.base_url, timeout=10.0) as client:
            if args.command == "add":
                resp = client.post(
                    "/items",
                    json={
                        "title": args.title,
                        "item_type": args.type,
                        "priority": args.priority,
                        "notes": args.notes,
                    },
                )
                resp.raise_for_status()
                item = resp.json()
                print(f"Created #{item['id']} [{item['item_type']}] {item['title']} ({item['priority']})")
                return 0

            if args.command == "list":
                params = {
                    k: v
                    for k, v in {
                        "status": args.status,
                        "priority": args.priority,
                        "item_type": args.type,
                    }.items()
                    if v is not None
                }
                resp = client.get("/items", params=params)
                resp.raise_for_status()
                items = resp.json()
                if not items:
                    print("No items match the selected filters.")
                    return 0
                for it in items:
                    print(
                        f"#{it['id']} | {it['item_type']:<5} | {it['status']:<9} | "
                        f"{it['priority']:<6} | streak={it['streak']} | {it['title']}"
                    )
                return 0

            if args.command == "complete":
                resp = client.patch(f"/items/{args.id}", json={"status": "completed"})
                resp.raise_for_status()
                item = resp.json()
                print(f"Completed #{item['id']}: {item['title']} (streak={item['streak']})")
                return 0

            if args.command == "delete":
                resp = client.delete(f"/items/{args.id}")
                resp.raise_for_status()
                print(f"Deleted item #{args.id}.")
                return 0

    except httpx.HTTPStatusError as exc:
        print(f"API error ({exc.response.status_code}): {exc.response.text}", file=sys.stderr)
        return 1
    except httpx.RequestError as exc:
        print(f"Connection error: {exc}. Is uvicorn running?", file=sys.stderr)
        return 1

    return 1


if __name__ == "__main__":
    raise SystemExit(main())