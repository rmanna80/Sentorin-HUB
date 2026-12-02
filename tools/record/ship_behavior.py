import sys
from sentinel_agent import cli
from sentinel_agent.config import AgentConfig
from sentinel_agent.transport import ServerClient
from sentinel_agent.telemetry.collector import ExportCollector
from sentinel_agent.telemetry.pump import run_cycle
from sentinel_detect import Engine
config = AgentConfig.load()
token = cli.load_token(config.server_url)
client = ServerClient(config.server_url, token)
dets = run_cycle(ExportCollector(sys.argv[1]), Engine(), client)
print("shipped", len(dets), "detections")
