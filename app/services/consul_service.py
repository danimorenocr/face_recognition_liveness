"""
Servicio de registro en Consul para ms-reconocimiento
"""
import os
import requests
import time
import atexit
import signal
import sys
from typing import Optional

class ConsulService:
    def __init__(self):
        self.consul_host = os.getenv('CONSUL_HOST', 'localhost')
        self.consul_port = int(os.getenv('CONSUL_PORT', '8500'))
        self.service_name = os.getenv('SERVICE_NAME', 'liveness-service')
        self.service_host = os.getenv('SERVICE_HOST', 'localhost')
        self.service_port = int(os.getenv('PORT', os.getenv('SERVICE_PORT', '4005')))
        self.service_id = f"{self.service_name}-{self.service_host}-{self.service_port}"
        
        self.consul_url = f"http://{self.consul_host}:{self.consul_port}"
        self.registered = False
        
    def register(self) -> bool:
        """Registra el servicio en Consul con health check TTL"""
        try:
            service_data = {
                "ID": self.service_id,
                "Name": self.service_name,
                "Address": self.service_host,
                "Port": self.service_port,
                "Tags": ["liveness", "facial-recognition", "biometric-auth"],
                "Check": {
                    "TTL": "10s",
                    "DeregisterCriticalServiceAfter": "30s"
                }
            }
            
            response = requests.put(
                f"{self.consul_url}/v1/agent/service/register",
                json=service_data
            )
            
            if response.status_code == 200:
                print(f"✅ Service registered in Consul as '{self.service_name}'")
                print(f"🔗 Consul UI: http://{self.consul_host}:{self.consul_port}/ui/dc1/services/{self.service_name}")
                self.registered = True
                
                # Registrar handlers para cleanup
                atexit.register(self.deregister)
                signal.signal(signal.SIGTERM, self._signal_handler)
                signal.signal(signal.SIGINT, self._signal_handler)
                
                return True
            else:
                print(f"❌ Failed to register service: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Error registering service in Consul: {e}")
            return False
    
    def send_heartbeat(self):
        """Envía heartbeat a Consul para mantener el servicio activo"""
        if not self.registered:
            return False
            
        try:
            response = requests.put(
                f"{self.consul_url}/v1/agent/check/pass/service:{self.service_id}"
            )
            return response.status_code == 200
        except Exception as e:
            print(f"❌ Error sending heartbeat: {e}")
            return False
    
    def deregister(self):
        """Desregistra el servicio de Consul"""
        if not self.registered:
            return
            
        try:
            response = requests.put(
                f"{self.consul_url}/v1/agent/service/deregister/{self.service_id}"
            )
            if response.status_code == 200:
                print(f"✅ Service deregistered from Consul")
                self.registered = False
        except Exception as e:
            print(f"❌ Error deregistering service: {e}")
    
    def _signal_handler(self, signum, frame):
        """Handler para señales de terminación"""
        print(f"\n🛑 Received signal {signum}, deregistering service...")
        self.deregister()
        sys.exit(0)


# Instancia global
consul_service: Optional[ConsulService] = None

def get_consul_service() -> ConsulService:
    """Obtiene la instancia global del servicio de Consul"""
    global consul_service
    if consul_service is None:
        consul_service = ConsulService()
    return consul_service
