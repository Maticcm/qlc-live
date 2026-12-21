import asyncio
import json
import os
from pathlib import Path

from websockets.asyncio.server import serve


async def check():
    plugin = (Path(os.environ["APPDATA"]) / "Elgato/StreamDeck/Plugins"
              / "local.qlc.djlighting.sdPlugin/plugin.mjs")
    node = Path(os.environ["APPDATA"]) / "Elgato/StreamDeck/NodeJS/24.22.1/node.exe"
    complete = asyncio.get_running_loop().create_future()

    async def host(socket):
        action = "local.qlc.djlighting.key"
        context = "simulated-xl-key"

        async def send(event):
            payload = {"coordinates": {"column": 0, "row": 0}, "settings": {"key": 0}}
            await socket.send(json.dumps(dict(event=event, action=action, context=context,
                                              payload=payload)))

        try:
            registered = json.loads(await socket.recv())
            assert registered == {"event": "registerPlugin", "uuid": "qlc-test"}
            await send("willAppear")
            async with asyncio.timeout(6):
                while True:
                    message = json.loads(await socket.recv())
                    if message["event"] == "setTitle" and message["payload"]["title"] == "Ember":
                        break
                await send("keyDown")
                await send("keyUp")
                active = (plugin.parent / "images/0-on.png").read_bytes()
                import base64
                expected_image = "data:image/png;base64," + base64.b64encode(active).decode()
                while True:
                    message = json.loads(await socket.recv())
                    if (message["event"] == "setImage"
                            and message["payload"]["image"] == expected_image):
                        break
                await send("keyDown")  # restore the previous off state
                await send("keyUp")
            complete.set_result("Elgato SDK registration, device event, QLC+ activation, and lit key image verified")
        except Exception as error:
            complete.set_exception(error)

    async with serve(host, "127.0.0.1", 0) as listener:
        port = listener.sockets[0].getsockname()[1]
        process = await asyncio.create_subprocess_exec(str(node), str(plugin), "-port", str(port),
                                                       "-pluginUUID", "qlc-test",
                                                       "-registerEvent", "registerPlugin", "-info", "{}")
        try:
            print(await asyncio.wait_for(complete, 12))
        finally:
            if process.returncode is None:
                process.terminate()
                await process.wait()


asyncio.run(check())
