import QtQuick

// Native QLC+ universe 1. Change its single output in place, keeping the
// clock, Simple Desk, running functions and controller feedback intact.
Item {
    id: route
    property var manager
    property bool online
    property string active: ""
    property string status: "Disconnected"
    property int microLine: -1
    property int targetLine: -1
    property string error: ""
    property string pending: ""
    readonly property bool usb: active === "Micro"
    readonly property bool ready: status === "Ready"
    readonly property string driver: "SoundSwitch Hardware"

    function patch() {
        if (!manager || !manager.universes.length) return null
        const universe = manager.universes[0].classRef
        return universe && universe.id === 0 && universe.outputPatchesCount === 1
            ? universe.outputPatch(0) : null
    }
    // QLC enumerates network interfaces in ArtNet.outputName. Bind to patch
    // notifications so idle USB checks never enumerate network adapters.
    readonly property var current: patch()
    readonly property bool localNet: !!current && current.pluginName === "ArtNet" && current.outputName === "127.0.0.1"
    property var hardware: null
    Component.onCompleted: {
        // Keep Art-Net and the entire desk usable even if the DLL is absent.
        try {
            hardware = Qt.createQmlObject('import QtQml; import LiveDMX 1.0; QtObject { readonly property var api: MicroPorts }', route).api
        } catch (e) { console.warn("SoundSwitch plugin unavailable", e) }
    }
    function scan() {
        const p = current
        const ports = hardware ? hardware.microPorts() : []
        const selected = p && p.pluginName === driver && ports.find(port => port.name === p.outputName)
        active = selected ? "Micro" : localNet ? "Art-Net" : ""
        const candidates = ports.filter(port => port.status === "Ready")
        microLine = candidates.length === 1 ? candidates[0].line : -1
        status = selected ? selected.status : !hardware ? "Plugin missing" :
                 candidates.length > 1 ? "Multiple devices" : candidates.length ? "Ready" : "Disconnected"
    }
    function available(target) {
        return target === "Micro" ? active === "Art-Net" && microLine >= 0 && online :
               target === "Art-Net" && usb
    }
    function selectOutput(target) {
        if (pending) return
        scan()
        if (!available(target)) { error = "Destination unavailable"; return }
        if (target === "Art-Net") {
            const local = manager.universeOutputSources(0).find(src =>
                src.plugin === "ArtNet" && src.name === "127.0.0.1")
            if (!local) { error = "Local Art-Net unavailable"; return }
            targetLine = local.line
        } else targetLine = microLine
        error = ""
        pending = target
        // Send dark frames to the previous destination before closing it.
        patch().blackout = true
        change.restart()
    }
    Timer {
        id: change
        interval: 130
        onTriggered: {
            const previous = route.patch()
            try {
                route.scan()
                if (route.available(route.pending) && (route.usb || route.targetLine === route.microLine)) {
                    const micro = route.pending === "Micro"
                    route.manager.setOutputPatch(0, micro ? route.driver : "ArtNet",
                                                 String(route.targetLine), 0)
                    route.scan()
                }
                if (route.active !== route.pending) route.error = "Output change failed"
            } finally {
                if (previous) previous.blackout = false
                route.pending = ""
            }
        }
    }
    Timer {
        running: route.online && !route.pending
        repeat: true
        triggeredOnStart: true
        interval: 400
        onTriggered: route.scan()
    }
    Timer {
        running: !route.online && route.usb
        interval: 1800
        onTriggered: route.selectOutput("Art-Net")
    }
}
