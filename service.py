import random 
from typing import Any, Optional
from database import LibraryDatabase


def validate_tc_kimlik(tc_no: str) -> bool:
    cleaned = tc_no.strip()
    if not (cleaned.isdigit() and len(cleaned) ==11 and cleaned[0] != "0"):
        return False

    digits = [int(ch) for ch in cleaned]
    odd_sum = sum(digits[0:9:2])
    even_sum = sum(digits[1:8:2])

    tenth_digit = ((odd_sum * 7) - even_sum) % 10
    if tenth_digit != digits[9]:
        return False

    eleventh_digit = sum(digits[0:10]) % 10
    return eleventh_digit == digits[10]


def generate_test_tc_kimlik(rng: Optional[random.Random] = None) -> str:
     generator = rng or random.Random()
     digits = [generator.randint(1, 9)] + [generator.randint(0, 9) for _ in range(8)]

     odd_sum = sum(digits[0:9:2])
     even_sum =sum(digits[1:8:2])
     digits.append(((odd_sum * 7) - even_sum) % 10)
     digits.append(sum(digits[0:10]) % 10)
     return "".join(str(d) for d in digits)


def _is_positive_int(value: Any) -> bool:
    return not isinstance(value, bool) and isinstance(value,int) and value > 0


class LibraryService:

    def __init__(self, db: LibraryDatabase) -> None:
        self.db = db

    def add_record(
        self,
        student_name: str,
        tc_no: str,
        book_title: str,
        borrow_days: int,
    ) -> dict[str, Any]:
        name = student_name.strip()
        tc = tc_no.strip()
        book = book_title.strip()

        if not name:
            raise ValueError("ogrenci adi soy adi bos birakilamaz.")
        if not validate_tc_kimlik(tc):
            raise ValueError("gecersiz TC Kimlik Numarasi.")
        if not book:
            raise  ValueError("kitap adi bos birakilamaz.")
        if not _is_positive_int(borrow_days) or borrow_days > 30:
            raise ValueError("odunc suresı 1 ile 30 gun arasinda pozitif tamsayi olmalidir.")

        record_id = self.db.create_record(name, tc, book, borrow_days)
        return {
            "id": record_id,
            "student_name": name,
            "tc_no": tc,
            "book_title": book,
            "borrow_days": borrow_days,
        }

    def get_records(self) -> list[dict[str, Any]]:
        """Tüm kayıtları döndürür."""
        return self.db.list_records()

    def get_record(self, record_id: int) -> Optional[dict[str, Any]]:
        """ID doğrulaması yaparak tek bir kaydı döndürür."""
        if not _is_positive_int(record_id):
            raise ValueError("Kayıt ID pozitif bir tam sayı olmalıdır.")
        return self.db.get_record_by_id(record_id)

    def delete_record(self, record_id: int) -> bool:
        """ID'nin pozitif tam sayı olduğunu doğrulayıp silme işlemini çağırır."""
        if not _is_positive_int(record_id):
            raise ValueError("Silinecek ID pozitif bir tam sayı olmalıdır.")
        return self.db.delete_record(record_id)

    def agent_execute(self, action: str, payload: dict[str, Any]) -> dict[str, Any]:
        """AI ajanların yapılandırılmış komutlarla servisi çağırması için arayüz."""
        if action == "add_record":
            tc = payload.get("tc_no") or generate_test_tc_kimlik()
            created = self.add_record(
                student_name=str(payload.get("student_name", "")),
                tc_no=str(tc),
                book_title=str(payload.get("book_title", "")),
                borrow_days=payload.get("borrow_days", 14),
            )
            return {"ok": True, "data": created}

        if action == "list_records":
            return {"ok": True, "data": self.get_records()}

        if action == "delete_record":
            record_id = payload.get("id")
            deleted = self.delete_record(record_id)
            return {"ok": True, "id": record_id, "deleted": deleted}

        raise ValueError(f"Desteklenmeyen aksiyon: {action}")
    