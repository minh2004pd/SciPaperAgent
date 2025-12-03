import arxiv
from models.arxiv_model import ArxivPaper
from typing import List

class ArxivFetcher:
    def __init__(self, max_results: int = 5):
        self.max_results = max_results
        # Cấu hình client: page_size, delay, num_retries để tránh bị chặn IP
        self.client = arxiv.Client(
            page_size=max_results,
            delay_seconds=3.0,
            num_retries=3
        )

    def fetch_latest_papers(self, query: str, date: str = None) -> List[ArxivPaper]:
        """
        Tìm kiếm các bài báo mới nhất trên Arxiv theo từ khóa.
        :param query: Từ khóa tìm kiếm (ví dụ: "RAG", "LLM Agents")
        :param date: Ngày cụ thể (YYYY-MM-DD) để lọc bài báo.
        """
        search_query = query
        if date:
            # Format: submittedDate:[YYYYMMDD0000 TO YYYYMMDD2359]
            clean_date = date.replace("-", "")
            date_filter = f" AND submittedDate:[{clean_date}0000 TO {clean_date}2359]"
            search_query += date_filter
            print(f"📥 [Arxiv] Đang tìm kiếm: '{query}' vào ngày {date}...")
        else:
            print(f"📥 [Arxiv] Đang tìm kiếm: '{query}'...")
        
        # SortBy.SubmittedDate để lấy bài mới nhất
        search = arxiv.Search(
            query=search_query,
            max_results=self.max_results,
            sort_by=arxiv.SortCriterion.SubmittedDate,
            sort_order=arxiv.SortOrder.Descending
        )

        results = []
        try:
            # generator
            for r in self.client.results(search):
                # 1. Cleaning: Arxiv summary thường chứa \n, cần thay thế bằng space
                clean_summary = r.summary.replace("\n", " ").strip()
                
                # 2. Extract ID: http://arxiv.org/abs/2101.12345 -> 2101.12345
                paper_id = r.entry_id.split('/')[-1]

                # 3. Mapping sang Model
                paper = ArxivPaper(
                    paper_id=paper_id,
                    title=r.title.replace("\n", " "), # Clean title luôn
                    summary=clean_summary,
                    authors=[a.name for a in r.authors],
                    categories=r.categories, # List['cs.AI', 'cs.LG']
                    pdf_url=r.pdf_url,
                    published_at=r.published
                )
                results.append(paper)
                
            print(f"✅ [Arxiv] Đã lấy thành công {len(results)} bài báo.")
            return results

        except Exception as e:
            print(f"❌ [Arxiv Error] Lỗi khi lấy dữ liệu: {e}")
            return []

    def fetch_paper_by_id(self, paper_id: str) -> ArxivPaper:
        """
        Lấy thông tin chi tiết của một bài báo theo ID.
        """
        try:
            search = arxiv.Search(id_list=[paper_id])
            r = next(self.client.results(search))
            
            clean_summary = r.summary.replace("\n", " ").strip()
            
            return ArxivPaper(
                paper_id=r.entry_id.split('/')[-1],
                title=r.title.replace("\n", " "),
                summary=clean_summary,
                authors=[a.name for a in r.authors],
                categories=r.categories,
                pdf_url=r.pdf_url,
                published_at=r.published
            )
        except StopIteration:
            print(f"❌ [Arxiv] Không tìm thấy bài báo với ID: {paper_id}")
            return None
        except Exception as e:
            print(f"❌ [Arxiv Error] Lỗi khi lấy bài báo {paper_id}: {e}")
            return None