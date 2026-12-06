from database import LibraryDatabase
from service import LibraryService, generate_test_tc_kimlik


def print_menu() -> None:
    print("\n=== Öğrenci Kütüphane Kayıt Sistemi ===")
    print("1) Kayıt Ekle")
    print("2) Kayıtları Listele")
    print("3) Test TC Kimlik No Üret")
    print("4) Kayıt Sil")
    print("5) Agent Simülasyonu Çalıştır")
    print("0) Çıkış")


def run_agent_demo(service: LibraryService) -> None:
    """Ajanın servis katmanını kullanarak ekleme, listeleme ve silme yapmasını gösterir."""
    print("\n[Agent] Kayıt ekleniyor...")
    added = service.agent_execute(
        "add_record",
        {
            "student_name": "Deniz Demir",
            "book_title": "Satranç",
            "borrow_days": 14,
        },
    )
    print("[Agent Çıktısı]:", added)

    print("[Agent] Kayıtlar listeleniyor...")
    listed = service.agent_execute("list_records", {})
    print("[Agent Çıktısı]:", listed)

    created_id = added["data"]["id"]
    print(f"[Agent] ID={created_id} kaydı siliniyor...")
    deleted = service.agent_execute("delete_record", {"id": created_id})
    print("[Agent Çıktısı]:", deleted)


def run() -> None:
    db = LibraryDatabase("library.db")
    service = LibraryService(db)

    while True:
        print_menu()
        choice = input("Seçiminiz: ").strip()

        if choice == "1":
            student_name = input("Öğrenci Ad Soyad: ")
            tc_no = input("TC Kimlik No: ")
            book_title = input("Kitap Adı: ")
            try:
                borrow_days = int(input("Ödünç Süresi (Gün, 1-30): ").strip())
                record = service.add_record(student_name, tc_no, book_title, borrow_days)
                print(
                    f"Kayıt eklendi -> ID: {record['id']} | {record['student_name']} "
                    f"(TC: {record['tc_no']}) | Kitap: {record['book_title']} | "
                    f"{record['borrow_days']} gün"
                )
            except ValueError as exc:
                print(f"Hata: {exc}")

        elif choice == "2":
            records = service.get_records()
            if not records:
                print("Henüz kayıt bulunmuyor.")
            else:
                for rec in records:
                    print(
                        f"[{rec['id']}] {rec['student_name']} | TC: {rec['tc_no']} | "
                        f"Kitap: {rec['book_title']} | {rec['borrow_days']} gün"
                    )

        elif choice == "3":
            print("Üretilen Test TC Kimlik No:", generate_test_tc_kimlik())

        elif choice == "4":
            raw_id = input("Silinecek kayıt ID: ").strip()
            try:
                record_id = int(raw_id)
                if service.delete_record(record_id):
                    print(f"ID {record_id} olan kayıt silindi.")
                else:
                    print(f"ID {record_id} ile eşleşen kayıt bulunamadı.")
            except ValueError as exc:
                print(f"Hata: {exc}")

        elif choice == "5":
            run_agent_demo(service)

        elif choice == "0":
            print("Çıkış yapılıyor...")
            break

        else:
            print("Geçersiz seçim, tekrar deneyin.")


if __name__ == "__main__":
    run()