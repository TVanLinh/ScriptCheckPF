import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
import time
import urllib3
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

URL = "url"

HEADERS = {
    "sec-ch-ua-platform": "\"Windows\"",
    "Authorization": "Bearer {}",  # thay token ở đây
    "Referer": "",
    "sec-ch-ua": "\"Chromium\";v=\"140\", \"Not=A?Brand\";v=\"24\", \"Google Chrome\";v=\"140\"",
    "sec-ch-ua-mobile": "?0",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
    "Accept": "application/json",
    "Content-Type": "application/json; charset=UTF-8"
}

def create_session():
    """
    Tạo session với retry strategy và SSL configuration.
    """
    session = requests.Session()
    
    # Configure retry strategy
    retry_strategy = Retry(
        total=3,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["POST"]
    )
    
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    
    return session

def fetch_page(page: int, session=None):
    """
    Gửi request lấy dữ liệu 1 page với retry mechanism.
    """
    payload = {
        "keyword": "",
        "officeUserIds": "",
        "departmentId": "",
        "type": "",
        "status": "",
        "startDate": "2025-03-01T00:00:00+0900",
        "endDate": "2025-08-31T00:00:00+0900",
        "page": page,
        "size": "100",
        "dayOff": False,
        "showLockDeleteUser": False,
        "jobTitle": "",
        "shouldOnlyDisplayConfiguredRequestOfUsers": False,
        "option": "OVERTIME",
        "newLogicJobTitle": True,
        "sort": "-targetDate"
    }

    try:
        # Use session if provided, otherwise create new request
        if session:
            resp = session.post(
                URL, 
                headers=HEADERS, 
                json=payload, 
                timeout=60,
                verify=False  # Disable SSL verification
            )
        else:
            resp = requests.post(
                URL, 
                headers=HEADERS, 
                json=payload, 
                timeout=60,
                verify=False  # Disable SSL verification
            )
            
        if resp.ok:
            return page, resp.json()
        else:
            return page, {"error": resp.status_code, "text": resp.text}
            
    except requests.exceptions.SSLError as e:
        print(f"❌ SSL Error on page {page}: {str(e)}")
        return page, {"error": "SSL_ERROR", "message": str(e)}
    except requests.exceptions.ConnectionError as e:
        print(f"❌ Connection Error on page {page}: {str(e)}")
        return page, {"error": "CONNECTION_ERROR", "message": str(e)}
    except requests.exceptions.Timeout as e:
        print(f"❌ Timeout Error on page {page}: {str(e)}")
        return page, {"error": "TIMEOUT_ERROR", "message": str(e)}
    except Exception as e:
        print(f"❌ Unexpected Error on page {page}: {str(e)}")
        return page, {"error": "UNEXPECTED_ERROR", "message": str(e)}

def main():
    pages_to_fetch = list(range(1, 100))
    results = {}
    
    # Create session with retry strategy
    session = create_session()

    print("🚀 Bắt đầu fetch dữ liệu với SSL bypass và retry mechanism...")
    
    with ThreadPoolExecutor(max_workers=100) as executor:  # Giảm số worker để tránh quá tải
        futures = [executor.submit(fetch_page, p, session) for p in pages_to_fetch]

        for future in as_completed(futures):
            page, data = future.result()
            results[page] = data
            if "error" in data:
                print(f"❌ Page {page} lỗi: {data['error']}")
                if "message" in data:
                    print(f"   Chi tiết: {data['message']}")
            else:
                requests_list = data.get("requests", [])
                total_records = data.get("totalRecords", "N/A")
                last_page = data.get("lastPage", False)
                print(
                    f"✅ Page {page}: lấy {len(requests_list)} bản ghi,"
                    f" totalRecords={total_records}, lastPage={last_page}"
                )

    successful_pages = sum(1 for data in results.values() if "error" not in data)
    failed_pages = len(results) - successful_pages
    
    print(f"\n📊 Tổng kết:")
    print(f"   - Tổng số page: {len(results)}")
    print(f"   - Thành công: {successful_pages}")
    print(f"   - Thất bại: {failed_pages}")
    
    if failed_pages > 0:
        print(f"\n⚠️  Các page bị lỗi:")
        for page, data in results.items():
            if "error" in data:
                print(f"   - Page {page}: {data['error']}")


if __name__ == "__main__":
    main()
