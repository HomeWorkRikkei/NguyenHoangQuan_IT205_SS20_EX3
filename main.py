import logging
import traceback

# Cấu hình logging theo chuẩn yêu cầu
logging.basicConfig(
    filename="tournament_app.log",
    level=logging.INFO,
    format="[%(asctime)s] - [%(levelname)s] - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

# Dữ liệu khởi tạo ban đầu
matches = [
    {
        "match_id": "M01",
        "team_a": "T1",
        "team_b": "GenG",
        "score_a": 2,
        "score_b": 1,
        "status": "Completed"
    },
    {
        "match_id": "M02",
        "team_a": "JDG",
        "team_b": "BLG",
        "score_a": 0,
        "score_b": 0,
        "status": "Pending"
    }
]

def determine_winner(match):
    """
    Xác định đội chiến thắng dựa trên kết quả trận đấu.
    
    Args:
        match (dict): Dictionary thông tin trận đấu.
    Returns:
        str: Tên đội thắng, "Draw" (Hòa), hoặc "Not Started" (Chưa diễn ra).
    """
    try:
        if match.get("status") == "Pending":
            return "Not Started"
        
        score_a = int(match["score_a"])
        score_b = int(match["score_b"])
        
        if score_a > score_b:
            return match["team_a"]
        elif score_b > score_a:
            return match["team_b"]
        else:
            return "Draw"
    except KeyError as e:
        logging.error(f"Thiếu key dữ liệu trong match: {e}")
        return "Data Error"
    except ValueError as e:
        logging.error(f"Dữ liệu tỷ số không hợp lệ: {e}")
        return "Data Error"

def display_matches(match_list):
    """Hiển thị danh sách lịch thi đấu và kết quả."""
    if not match_list:
        print("\nHiện chưa có trận đấu nào trong hệ thống.")
        logging.info("User viewed an empty match list.")
        return

    print("\n--- LỊCH THI ĐẤU & KẾT QUẢ ---")
    print(f"{'Mã trận':<10} | {'Đội A':<15} | {'Đội B':<15} | {'Tỷ số':<7} | Trạng thái")
    print("-" * 70)
    
    for m in match_list:
        try:
            score_str = f"{m['score_a']}-{m['score_b']}"
            print(f"{m['match_id']:<10} | {m['team_a']:<15} | {m['team_b']:<15} | {score_str:<7} | {m['status']}")
        except KeyError:
            print(f"{m.get('match_id', 'N/A'):<10} | Lỗi trích xuất dữ liệu trận đấu này!")
            
    logging.info("User viewed the match list.")

def add_match(match_list):
    """Thêm một trận đấu mới vào hệ thống."""
    print("\n--- THÊM TRẬN ĐẤU MỚI ---")
    match_id = input("Nhập mã trận đấu: ").strip()
    if not match_id:
        print("\nMã trận đấu không được để trống.")
        logging.warning("User tried to add a match with empty match ID.")
        return

    # Kiểm tra trùng mã trận
    if any(m['match_id'] == match_id for m in match_list):
        print(f"\nLỗi: Mã trận đấu {match_id} đã tồn tại.")
        logging.warning(f"Match ID {match_id} already exists.")
        return

    team_a = input("Nhập tên Đội A: ").strip()
    team_b = input("Nhập tên Đội B: ").strip()
    if not team_a or not team_b:
        print("\nTên đội không được để trống.")
        logging.warning("User tried to add a match with empty team name.")
        return

    new_match = {
        "match_id": match_id,
        "team_a": team_a,
        "team_b": team_b,
        "score_a": 0,
        "score_b": 0,
        "status": "Pending"
    }
    match_list.append(new_match)
    print(f"\nThành công: Đã thêm trận đấu {match_id}.")
    logging.info(f"Match {match_id} added successfully")

def input_score(team_label):
    """Hàm helper ép trọng tài nhập đúng số nguyên >= 0."""
    while True:
        try:
            val_str = input(f"Nhập điểm {team_label}: ").strip()
            val = int(val_str)
            if val < 0:
                print("\nĐiểm số phải lớn hơn hoặc bằng 0.")
                logging.error(f"Negative score input detected: {val}")
                continue
            return val
        except ValueError as e:
            print("\nĐiểm số phải là số nguyên. Vui lòng nhập lại.")
            logging.error(f"Invalid score input. Error: {e}")

def update_score(match_list):
    """Cập nhật tỷ số và trạng thái trận đấu."""
    print("\n--- CẬP NHẬT TỶ SỐ TRẬN ĐẤU ---")
    match_id = input("Nhập mã trận đấu cần cập nhật: ").strip()
    
    target_match = next((m for m in match_list if m['match_id'] == match_id), None)
    if not target_match:
        print(f"\nKhông tìm thấy trận đấu mang mã {match_id}.")
        logging.warning(f"User tried to update non-existing match {match_id}")
        return

    print(f"\nTrận đấu: {target_match['team_a']} vs {target_match['team_b']} ({target_match['status']})")
    score_a = input_score(f"Đội A ({target_match['team_a']})")
    score_b = input_score(f"Đội B ({target_match['team_b']})")

    # Xử lý Edge Case lỗi logic ẩn tỷ số 0-0
    if score_a == 0 and score_b == 0:
        confirm = input("Tỷ số đang là 0-0. Trọng tài có xác nhận trận đã hoàn thành không? (y/n): ").strip().lower()
        if confirm == 'y':
            target_match["status"] = "Completed"
        else:
            target_match["status"] = "Pending"
    else:
        target_match["status"] = "Completed"

    target_match["score_a"] = score_a
    target_match["score_b"] = score_b
    
    print(f"\nThành công: Đã cập nhật tỷ số trận đấu {match_id}.")
    logging.info(f"Match {match_id} score updated successfully")

def generate_report(match_list):
    """Kết xuất báo cáo thống kê các trận đấu hoàn thành."""
    print("\n--- BÁO CÁO THỐNG KÊ GIẢI ĐẤU ---")
    completed_matches = [m for m in match_list if m.get("status") == "Completed"]
    
    if not completed_matches:
        print("Chưa có trận đấu nào hoàn thành.")
        print("Tổng số trận đã hoàn thành: 0")
    else:
        for m in completed_matches:
            winner = determine_winner(m)
            print(f"{m['match_id']}: {m['team_a']} {m['score_a']}-{m['score_b']} {m['team_b']} | Kết quả: {winner}")
        print(f"\nTổng số trận đã hoàn thành: {len(completed_matches)}")
        
    logging.info("User generated tournament report.")

def main():
    """Luồng chạy menu chính của chương trình."""
    while True:
        print("\n===== HỆ THỐNG QUẢN LÝ GIẢI ĐẤU RIKKEI ESPORTS =====")
        print("1. Hiển thị lịch thi đấu & Kết quả")
        print("2. Thêm trận đấu mới")
        print("3. Cập nhật tỷ số trận đấu")
        print("4. Báo cáo thống kê")
        print("5. Thoát chương trình")
        print("==================================================")
        
        choice = input("Chọn chức năng (1-5): ").strip()
        
        if choice == "1":
            display_matches(matches)
        elif choice == "2":
            add_match(matches)
        elif choice == "3":
            update_score(matches)
        elif choice == "4":
            generate_report(matches)
        elif choice == "5":
            print("\nĐang đóng hệ thống... Tạm biệt!")
            logging.info("System shutdown successfully.")
            break
        else:
            print("\nLựa chọn không hợp lệ! Vui lòng chọn lại từ 1 đến 5.")
            logging.warning("Invalid menu choice selected")

if __name__ == "__main__":
    main()