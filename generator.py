import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36"
SEC_CH_UA = '"Chromium";v="158", "Google Chrome";v="158", "Not/A)Brand";v="99"'

class HMEGenerator:
    params = {
        "clientBuildNumber": "2616Build17",
        "clientMasteringNumber": "2616Build17",
        "clientId": "",
        "dsid": "",
    }
    host = "p132-maildomainws.icloud.com"

    def __init__(self, cookies):
        self.cookies = cookies
        self.session = self.get_session()

    def get_session(self):
        session = requests.Session()
        session.verify = False
        session.headers.update({
            "Host": self.host,
            "Connection": "keep-alive",
            "sec-ch-ua-platform": '"Windows"',
            "User-Agent": USER_AGENT,
            "sec-ch-ua": SEC_CH_UA,
            "Content-Type": "text/plain",
            "sec-ch-ua-mobile": "?0",
            "Accept": "*/*",
            "Origin": "https://www.icloud.com",
            "Sec-Fetch-Site": "same-site",
            "Sec-Fetch-Mode": "cors",
            "Sec-Fetch-Dest": "empty",
            "Referer": "https://www.icloud.com/",
            "Accept-Language": "en,pl;q=0.9,en-US;q=0.8",
            "Cookie": self.cookies.strip(),
        })
        return session

    def get_all_emails(self):
        try:
            url = f"https://{self.host}/v2/hme/list"
            response = self.session.get(url, params=self.params)

            status_code = response.status_code

            if status_code != 200:
                raise Exception(f"Bad status code: {status_code}")

            return response.json()
        except Exception as e:
            print(f"Error: {e}")
            return None

    def parse_emails(self, response_body: dict) -> list:
        parsed_emails = []

        for email in response_body["result"]["hmeEmails"]:
            parsed_email = {
                "hme": email["hme"],
                "forwarding_to": email["forwardToEmail"],
                "label": email["label"],
                "note": email["note"],
                "date": email["createTimestamp"],
                "active": email["isActive"],
            }

            parsed_emails.append(parsed_email)

        return parsed_emails        

    def generate_new_email(self):
        try:
            url = f"https://{self.host}/v1/hme/generate"
            response = self.session.post(url, params=self.params, json={"langCode": "en-us"})

            status_code = response.status_code

            if status_code != 200:
                raise Exception(f"Bad status code: {status_code}")

            return response.json()
        except Exception as e:
            print(f"Error: {e}")
            return None

    def parse_genereted_email(self, response_body: dict) -> dict:   
        parser_email = {
            "email": response_body["result"]["hme"]
        }
        return parser_email

    def reserve_email(self, email, label: str = "HME Generator", note: str = ""):
        try:
            url = f"https://{self.host}/v1/hme/reserve"
            payload = {
                "hme": email,
                "label": label.strip() if label and label.strip() else "HME Generator",
                "note": note or "",
            }
            response = self.session.post(url, params=self.params, json=payload)

            status_code = response.status_code

            if status_code != 200:
                raise Exception(f"Bad status code: {status_code}")

            return response.json()
        except Exception as e:
            print(f"Error: {e}")
            return None

    def parse_reserved_email(self, response_body: dict) -> dict:   
        parser_email = {
            "email": response_body["result"]["hme"]
        }   
        return parser_email