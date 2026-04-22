from typing import Dict, Any
from tools.tool_manager import NexusTool

class ClockTool(NexusTool):
    def __init__(self):
        super().__init__('clock_tool', 'Retorna a hora atual', 'custom')
    
    async def execute(self, *args, **kwargs) -> Dict:
        import datetime
        return {'success': True, 'time': datetime.datetime.now().strftime('%H:%M:%S')}