# این اسکریپت فقط از فیپیران و کتابخانه Fima استفاده می‌کند.
# اگر اتصال برقرار نشود، خطا را ذخیره می‌کند و داده قبلی را دست‌کاری نمی‌کند.

import json
import os
from datetime import datetime, timezone
from pathlib import Path

OUTPUT = Path("docs/data/funds.json")
OUTPUT.parent.mkdir(parents=True, exist_ok=True)

def save_result(result):
    OUTPUT.write_text(
        json.dumps(result, ensure_ascii=False, indent=2, default=str),
        encoding="utf-8"
    )

def main():
    now = datetime.now(timezone.utc).isoformat()
    try:
        # تابع رسمی دریافت فهرست صندوق‌ها از Fima
        from fima import get_all_funds
        funds = get_all_funds()

        if funds is None:
            raise RuntimeError("فیپیران خروجی خالی برگرداند.")

        # تبدیل خروجی به فهرست قابل ذخیره در JSON
        if hasattr(funds, "to_dict"):
            records = funds.to_dict(orient="records")
        elif isinstance(funds, list):
            records = funds
        else:
            raise TypeError("نوع داده دریافتی از Fima قابل تبدیل نیست.")

        if not records:
            raise RuntimeError("فهرست صندوق‌ها خالی است.")

        save_result({
            "status": "success",
            "source": "FIPIRAN",
            "updated_at": now,
            "count": len(records),
            "error": None,
            "funds": records
        })
        print(f"FIPIRAN_OK count={len(records)}")
        output_file = os.environ.get("GITHUB_OUTPUT")
        if output_file:
            with open(output_file, "a", encoding="utf-8") as handle:
                handle.write("success=true\\n")
    except Exception as exc:
        # در صورت خطا، اگر قبلاً داده موفق داشته‌ایم آن را حفظ می‌کنیم.
        old = None
        if OUTPUT.exists():
            try:
                old = json.loads(OUTPUT.read_text(encoding="utf-8"))
            except Exception:
                old = None

        if old and old.get("status") == "success" and old.get("funds"):
            old["last_check_at"] = now
            old["last_error"] = str(exc)
            save_result(old)
        else:
            save_result({
                "status": "error",
                "source": "FIPIRAN",
                "updated_at": now,
                "error": str(exc),
                "funds": []
            })
        print(f"FIPIRAN_ERROR {type(exc).__name__}: {exc}")
        output_file = os.environ.get("GITHUB_OUTPUT")
        if output_file:
            with open(output_file, "a", encoding="utf-8") as handle:
                handle.write("success=false\\n")
        # تست اتصال شکست خورد، اما انتشار خود داشبورد باید ادامه پیدا کند.

if __name__ == "__main__":
    main()