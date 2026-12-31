"""Single VM, loopback only. Simulate process inputs. Ignition in the VM performs all monitoring."""
import asyncio, math, time
from pymodbus.server import ModbusTcpServer
from pymodbus.datastore import ModbusDeviceContext, ModbusServerContext, ModbusSequentialDataBlock
from pymodbus.constants import ExcCodes
PORTS = {"A":1502, "B":1503}
PRESETS = {"A":(6500,1200), "B":(4200,850)}
MODES = ("normal","zero","freeze","offline","fault","open","live","custom")
class Inputs(ModbusDeviceContext):
    def getValues(self, func_code, address, count=1):
        if func_code not in (2,4):
            return ExcCodes.ILLEGAL_FUNCTION
        return super().getValues(func_code,address,count)

    def setValues(self, *args, **kwargs):
        return ExcCodes.ILLEGAL_FUNCTION

class RTU:
    def __init__(self, site):
        self.site = site
        self.hb = 100 if site=="A" else 200
        self.mode, self.server = "normal", None
        self.raw = PRESETS[site]
        self.store = Inputs(ir=ModbusSequentialDataBlock(1,[0]*3),
                            di=ModbusSequentialDataBlock(1,[False]*3))
        self.ctx = ModbusServerContext(devices={1:self.store},single=False)
        self.lock = asyncio.Lock()
        self.since = time.monotonic()
        self.publish()

    def publish(self):
        if self.mode in ("freeze","offline"):
            return
        elapsed = time.monotonic()-self.since
        level, pressure = self.raw
        if self.mode=="zero":
            level = 0
        if self.mode=="live":
            level += round(950*math.sin(elapsed/6))
            pressure += round(80*math.sin(elapsed/4))
        cmd = self.mode in ("fault","open")
        opened = self.mode=="open" and elapsed >= 2
        closed = not cmd or self.mode=="fault"
        self.store.store["i"].setValues(1,[level,pressure,self.hb])
        self.store.store["d"].setValues(1,[cmd,opened,closed])

    async def switch(self, mode, raw):
        async with self.lock:
            if mode=="offline" and self.server:
                await self.server.shutdown()
                self.server = None
            elif mode!="offline" and not self.server:
                server = ModbusTcpServer(self.ctx,address=(host, PORTS[self.site]))
                await server.serve_forever(background=True)
                self.server = server
            self.mode, self.raw, self.since = mode, raw, time.monotonic()
            self.publish()

async def clock():
    while True:
        await asyncio.sleep(1)
        for rtu in rtus.values():
            if rtu.mode not in ("freeze","offline"):
                rtu.hb = (rtu.hb+1)%65536
                rtu.publish()


HELP = """
  A live        Moving level and pressure
  A zero        Valid zero level
  A raw 1234 456   Set level and pressure counts
  A freeze      Freeze heartbeat and inputs, keep TCP open
  A offline     Stop this station's TCP listener
  A open        Simulate successful opening
  A fault       Request open, keep closed feedback
  A normal      Restore preset and resume publishing
  Replace A with B for the other station. Type help or quit.
"""

async def main():
    global rtus
    rtus = {site:RTU(site) for site in PORTS}
    task = asyncio.create_task(clock())
    try:
        for site,rtu in rtus.items():
            await rtu.switch("normal", PRESETS[site])
            print("Station",site,"listening on",host,PORTS[site],"Unit 1",flush=True)
        print(HELP)
        while True:
            try:
                line = (await asyncio.to_thread(input,"RTU > ")).lower().split()
            except EOFError:
                break
            if line == ["quit"]:
                break
            if len(line)<2 or line[0].upper() not in PORTS:
                print(HELP)
                continue
            site,mode = line[0].upper(),line[1]
            raw = PRESETS[site]
            if mode=="raw" and len(line)==4:
                try:
                    raw = int(line[2]),int(line[3])
                    if not (0<=raw[0]<=10000 and 0<=raw[1]<=5000):
                        raise ValueError
                    mode="custom"
                except ValueError:
                    print("Enter integers: level 0..10000, pressure 0..5000")
                    continue
            elif len(line)!=2 or mode not in MODES[:-1]:
                print(HELP)
                continue
            await rtus[site].switch(mode,raw)
            print(site,"input mode:",mode, flush=True)
    finally:
        task.cancel()
        for r in rtus.values():
            if r.server:
                await r.server.shutdown()

if __name__=="__main__":
    host = "127.0.0.1"
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
