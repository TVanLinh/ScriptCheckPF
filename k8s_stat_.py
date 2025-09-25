import subprocess
import time
from datetime import datetime

NAMESPACE = "namespace"
OUTPUT_FILE = "kubectl_top_pod.log"

while True:
    try:
        # chạy kubectl top pod
        result = subprocess.run(
            ["kubectl", "top", "pod", "-n", NAMESPACE],
            capture_output=True, text=True
        )

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(OUTPUT_FILE, "a", encoding="utf-8") as f:
            f.write(f"\nTime: {now} \n")
            f.write(result.stdout)
            if result.stderr:
                f.write("\n[stderr]\n" + result.stderr)

        print(f"Đã ghi kết quả lúc {now}")
        time.sleep(1)

    except KeyboardInterrupt:
        print("Đã dừng script")
        break
