import json
import re
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse
import db as database
import reservations


class Api(BaseHTTPRequestHandler):
    db = None

    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/free-tables":                                          # UC1 Check Table Availability
            query = parse_qs(url.query)
            try:
                guests = int(query["guests"][0])
                return self.run(200, reservations.free_tables, query["startsAt"][0], guests)
            except (KeyError, ValueError):
                return self.answer(400, {"error": "startsAt and guests are required"})
        match = re.fullmatch(r"/reservations/(\d+)", url.path)
        if match:
            return self.run(200, reservations.get, int(match[1]))
        self.answer(404, {"error": "no such address"})

    def do_POST(self):
        if self.path == "/reservations":
            body = self.read_json()
            if not all(key in body for key in ("guestId", "tableId", "startsAt", "partySize")):
                return self.answer(400, {"error": "guestId, tableId, startsAt and partySize are required"})
            return self.run(201, reservations.reserve, body["guestId"], body["tableId"], body["startsAt"],
                            body["partySize"], body.get("note"))
        match = re.fullmatch(r"/reservations/(\d+)/(confirm|decline|cancel|seat)", self.path)
        if match:
            return self.run(200, reservations.change, int(match[1]), match[2], self.read_json().get("hostId"))
        self.answer(404, {"error": "no such address"})

    def run(self, success_status, operation, *arguments):
        try:
            self.answer(success_status, operation(self.db, *arguments))
        except reservations.NotAllowed as rule:
            self.answer(409, {"error": str(rule), **rule.details})
        except reservations.NotFound as missing:
            self.answer(404, {"error": str(missing)})
        except reservations.BadRequest as broken:
            self.answer(400, {"error": str(broken)})

    def read_json(self):
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            return body if isinstance(body, dict) else {}
        except json.JSONDecodeError:
            return {}

    def answer(self, status, body):
        data = json.dumps(body, ensure_ascii=False, indent=2).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


def serve(db, port=8000):
    Api.db = db
    return HTTPServer(("127.0.0.1", port), Api)


if __name__ == "__main__":
    server = serve(database.connect("restaurant.db", demo_data=True))
    print("Restaurant table reservations API: http://localhost:8000/free-tables?startsAt=2030-06-15T19:00&guests=2   (stop with Ctrl+C)")
    server.serve_forever()