# main.py
from data.ds_pipeline import DataIngestionPipeline

import argparse

def main():
    # 1. Parse Arguments
    parser = argparse.ArgumentParser(description="Arxiv Data Ingestion Pipeline")
    parser.add_argument("--date", type=str, help="Filter papers by date (YYYY-MM-DD)")
    parser.add_argument("--topic", type=str, help="Specific topic to run")
    parser.add_argument("--max-papers", type=int, default=5, help="Max papers per topic")
    
    args = parser.parse_args()

    # 2. Khởi tạo Pipeline
    pipeline = DataIngestionPipeline()

    try:
        # 3. Xác định topics
        if args.topic:
            topics = [args.topic]
        else:
            topics = [
                "Graph RAG",
                "Multi-Agent Systems", 
                "Self-Correction LLM"
            ]

        # 4. Chạy quy trình
        for topic in topics:
            pipeline.run(topic=topic, max_papers=args.max_papers, date=args.date)
            print("-" * 50)

    except KeyboardInterrupt:
        print("\n🛑 Người dùng dừng chương trình.")
    except Exception as e:
        print(f"\n❌ Lỗi hệ thống: {e}")
    finally:
        # 5. Đóng kết nối an toàn
        pipeline.close()

if __name__ == "__main__":
    main()