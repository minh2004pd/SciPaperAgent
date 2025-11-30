import schedule
import time
import subprocess
import datetime
import argparse
import sys

def job():
    # Lấy ngày hiện tại
    today = datetime.date.today().strftime("%Y-%m-%d")
    print(f"\n⏰ [Scheduler] Bắt đầu chạy job cho ngày: {today}")
    
    try:
        # Gọi main.py với tham số --date
        # Sử dụng sys.executable để đảm bảo dùng đúng python interpreter hiện tại
        cmd = [sys.executable, "main.py", "--date", today, "--max-papers", "5"]
        
        result = subprocess.run(cmd, capture_output=False, text=True)
        
        if result.returncode == 0:
            print(f"✅ [Scheduler] Job hoàn tất thành công cho ngày {today}")
        else:
            print(f"❌ [Scheduler] Job thất bại với exit code {result.returncode}")
            
    except Exception as e:
        print(f"❌ [Scheduler] Lỗi ngoại lệ: {e}")

def main():
    parser = argparse.ArgumentParser(description="Daily Arxiv Ingestion Scheduler")
    parser.add_argument("--time", type=str, default="09:00", help="Time to run daily (HH:MM), default 09:00")
    parser.add_argument("--now", action="store_true", help="Run immediately once then schedule")
    
    args = parser.parse_args()
    
    print(f"🚀 Scheduler đã khởi động! Sẽ chạy hàng ngày vào lúc {args.time}")
    
    # Schedule job
    schedule.every().day.at(args.time).do(job)
    
    # Nếu muốn chạy ngay lập tức
    if args.now:
        print("⚡ Running immediately as requested...")
        job()
    
    # Vòng lặp chính
    while True:
        schedule.run_pending()
        time.sleep(60) # Check mỗi phút

if __name__ == "__main__":
    main()
