import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs

from .feed import load, search


# Find the dataset relative to this file
DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"


class JobFeedHandler(BaseHTTPRequestHandler):

    def do_GET(self):

        # Step 1: Read the requested URL
        parsed_url = urlparse(self.path)

        # Step 2: Check the endpoint
        if parsed_url.path != "/jobs":
            self.send_error(404, "Endpoint not found")
            return

        # Step 3: Extract query parameters
        params = parse_qs(parsed_url.query)

        city = params.get("city", [None])[0]
        role = params.get("q", [None])[0]

        # Step 4: Load jobs and apply filters
        jobs = load(DATA_PATH)

        results = search(
            jobs,
            city=city,
            role_contains=role,
            fresher_only=True
        )

        # Step 5: Convert Python list into JSON
        response = json.dumps(results).encode("utf-8")

        # Step 6: Send HTTP response
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(response)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()

        self.wfile.write(response)


def main():

    port = int(os.environ.get("PORT", 8000))

    server = HTTPServer(
        ("0.0.0.0", port),
        JobFeedHandler
    )

    print(f"Server running on port {port}")

    server.serve_forever()
    
    
if __name__ == "__main__":
    main()