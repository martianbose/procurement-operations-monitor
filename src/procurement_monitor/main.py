import argparse, os, uvicorn
def main():
    p=argparse.ArgumentParser();p.add_argument("command",choices=["serve"]);p.add_argument("--host",default=os.environ.get("HOST","127.0.0.1"));p.add_argument("--port",type=int,default=int(os.environ.get("PORT","8000")));a=p.parse_args();uvicorn.run("procurement_monitor.api:app",host=a.host,port=a.port)
