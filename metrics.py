import subprocess, time, json, csv, re

namespace = "namespace"
output = "metrics.csv"

with open(output, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["timestamp","pod_name","container_name","cpu_usage_m","memory_usage_mb","memory_limit_mb"])

while True:
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    top_out = subprocess.check_output(["kubectl", "top", "pod", "-n", namespace, "--containers", "--no-headers"], text=True)
    for line in top_out.strip().splitlines():
        pod, container, cpu, mem = line.split()
        cpu_m = cpu.rstrip("m")
        mem_mb = mem.rstrip("Mi")

        # Lấy memory limit từ pod spec
        pod_json = subprocess.check_output(["kubectl", "get", "pod", pod, "-n", namespace, "-o", "json"], text=True)
        pod_spec = json.loads(pod_json)
        limit_str = ""
        for c in pod_spec["spec"]["containers"]:
            if c["name"] == container:
                limit_str = c.get("resources", {}).get("limits", {}).get("memory", "")
        if limit_str.endswith("Mi"):
            limit_mb = limit_str[:-2]
        elif limit_str.endswith("Gi"):
            limit_mb = str(int(float(limit_str[:-2]) * 1024))
        else:
            limit_mb = ""

        with open(output, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([timestamp, pod, container, cpu_m, mem_mb, limit_mb])

    time.sleep(1)
