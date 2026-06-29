from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import RedirectResponse
import httpx
import re
import os
import urllib
from .logger_config import setup_logger

# Setup logger
logger = setup_logger()

app = FastAPI()

class SimpleCAS:
    def __init__(self, opts=None):
        self.conf = {}
        # Use config file or default values
        config_file = opts.get('config_file') if opts and 'config_file' in opts else "../conf/cas.ini"
        if os.path.exists(config_file):
            with open(config_file, 'r') as file:
                # Parsing ini file into conf (assuming key=value format)
                self.conf = dict(line.strip().split('=') for line in file if '=' in line)
        
        # Enable debugging based on opts or config
        self.debug = opts.get('debug', True) if opts else self.conf.get('debug', True)
        self.conf['service'] = opts.get('service', 'https://academica.aws.wayne.edu/cas') if opts else self.conf.get('service', 'https://academica.aws.wayne.edu/cas')
        self.username = None

    def get_username(self):
        return self.username

    def has_accessid(self):
        return bool(re.match(r'^[a-z]{2}[0-9]{4}$', self.username))

    def get_accessid(self):
        return self.username if self.has_accessid() else None

    async def auth(self, request: Request):
        # If already authenticated
        if self.username:
            return True

        ticket = request.query_params.get("ticket")
        logger.debug(f"Ticket: {ticket}")
        ticket = urllib.parse.quote_plus(ticket) if ticket else None
        if not ticket:
            redirect_url=self.get_redirect_url(request)
            logger.debug(f"Redirecting to: {redirect_url}")
            return RedirectResponse(redirect_url)
        
        response = await self.response_for_ticket(ticket, request)
        logger.debug(f"Response: {response}")
        if response:
            self.username = self.get_uid(response)
            return True if self.username else False

        # Invalid ticket, send user for a new one
        return RedirectResponse(self.get_redirect_url(request))

    def logout(self):
        return RedirectResponse(self.get_logout_url())

    def get_logout_url(self):
        return f"{self.conf['service']}/logout"

    def get_redirect_url(self,request: Request):
        return f"{self.conf['service']}/login?service={self.get_app_url(request)}"

    def get_validate_url(self, ticket, request: Request):
        return f"{self.conf['service']}/serviceValidate?ticket={ticket}&service={self.get_app_url(request)}"

    async def response_for_ticket(self, ticket, request: Request):
        cas_url = self.get_validate_url(ticket,request)
        logger.debug(f"CAS URL: {cas_url}")
        async with httpx.AsyncClient() as client:
            response = await client.get(cas_url)
            if self.debug:
                print(f"CAS Response: {response.text}")
            return response.text if "cas:authenticationSuccess" in response.text else None

    def get_uid(self, response):
        match = re.search(r"<cas:authenticationSuccess>.*?<cas:user>(\S+)</cas:user>", response)
        return match.group(1) if match else None

    def get_app_url(self, request: Request):
        proto = 'https://' if request.url.scheme == 'https' else 'http://'
        #domain = self.get_domain(request)
        host = request.headers.get("x-forwarded-host", request.url.hostname)
        port = f":{request.url.port}" if request.url.port else ''
        path = request.url.path
        query = "?"+request.url.query if request.url.query else ''
        return f"{proto}{host}{port}{path}{query}"

    # def is_https(self, request):
    #     if 'HTTP_X_FORWARDED_PROTO' in request.headers:
    #         return request.headers['HTTP_X_FORWARDED_PROTO'] == 'https'
    #     return request.scheme == 'https'
    
    # def get_domain(self, request):
    #     if 'HTTP_X_FORWARDED_HOST' in request.headers:
    #         return request.headers['HTTP_X_FORWARDED_HOST'].split(',')[0]
    #     elif 'HTTP_HOST' in request.headers:
    #         return request.headers['HTTP_HOST']
    #     return request.server_name


# Instantiate CAS instance
simple_cas = SimpleCAS()

@app.get("/login")
async def login(request: Request):
    if await simple_cas.auth(request):
        return {"username": simple_cas.get_username()}
    return {"error": "Authentication failed"}

@app.get("/logout")
async def logout():
    return simple_cas.logout()
