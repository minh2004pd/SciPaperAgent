!/bin/bash

# Kiểm tra tham số đầu vào
# Nếu không có tham số, mặc định là ngày hiện tại
if [ "$#" -eq 0 ]; then
    START_DATE=$(date +%Y-%m-%d)
    echo "ℹ️  Không có tham số ngày, sử dụng ngày hiện tại: $START_DATE"
elif [ "$#" -eq 1 ]; then
    START_DATE=$1
else
    echo "Usage: $0 [start_date]"
    echo "Example: $0 2024-01-01"
    echo "If no date provided, defaults to today."
    echo "Script will run from <start_date> to TODAY."
    exit 1
fi
END_DATE=$(date +%Y-%m-%d)

# Chuyển đổi ngày sang giây để so sánh
current_date_sec=$(date -d "$START_DATE" +%s)
end_date_sec=$(date -d "$END_DATE" +%s)

echo "🚀 Bắt đầu xử lý dữ liệu từ $START_DATE đến $END_DATE..."

# Vòng lặp qua từng ngày
while [ "$current_date_sec" -le "$end_date_sec" ]; do
    # Format ngày hiện tại thành YYYY-MM-DD
    current_date_str=$(date -d "@$current_date_sec" +%Y-%m-%d)
    
    echo "=================================================="
    echo "📅 Đang xử lý ngày: $current_date_str"
    echo "=================================================="
    
    # Gọi python main.py với tham số --date
    # Sử dụng uv run để đảm bảo môi trường python đúng
    uv run python main_sync_data.py --date "$current_date_str" --max-papers 3
    
    # Kiểm tra exit code
    if [ $? -ne 0 ]; then
        echo "❌ Lỗi khi xử lý ngày $current_date_str. Dừng script."
        exit 1
    fi
    
    # Tăng thêm 1 ngày (86400 giây)
    current_date_sec=$((current_date_sec + 86400))
    
    # Nghỉ 1 chút để tránh spam API quá mức (optional)
    sleep 2
done

echo "✅ Hoàn tất xử lý batch từ $START_DATE đến $END_DATE!"
