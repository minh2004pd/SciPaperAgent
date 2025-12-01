import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.search_service import SearchService

def main():
    print("🚀 Initializing Search Service...")
    search_service = SearchService()
    
    query = "graph neural networks"
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
        
    print(f"\n🔎 Performing Hybrid Search for: '{query}'")
    
    try:
        results = search_service.search(query, top_k=3, alpha=0.6)
        
        if not results:
            print("📭 No results found.")
        else:
            print(f"\n✅ Found {len(results)} results:\n")
            for i, res in enumerate(results):
                print(f"--- Result #{i+1} (Score: {res['score']:.4f}) ---")
                print(f"📄 Title: {res['title']}")
                print(f"🔗 URL: {res['url']}")
                
                context = res.get("graph_context", {})
                if context:
                    print("🕸️  Graph Context:")
                    if context.get("summary"):
                        print(f"   - Summary: {context['summary'][:100]}...")
                    if context.get("concepts"):
                        print(f"   - Concepts: {', '.join(context['concepts'][:5])}")
                    if context.get("authors"):
                        print(f"   - Authors: {', '.join(context['authors'][:3])}")
                    if context.get("related_papers_titles"):
                        print(f"   - Related Papers: {', '.join(context['related_papers_titles'])}")
                else:
                    print("   (No graph context found)")
                print("")
                
    except Exception as e:
        print(f"❌ Error during search: {e}")
    finally:
        search_service.close()

if __name__ == "__main__":
    main()
