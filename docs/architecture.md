# Architecture

How the board, the firmware and the host tools fit together. The software is called Wireless Dev Bridge; ESP-RFLINK is the board.

## Host Tools And Transports

```mermaid
graph LR
    subgraph Host
        CLI["Python CLI<br/>(wdb)"]
        SDK["Python SDK<br/>(WirelessDevBridge)"]
        WB["Local Web Workbench<br/>(FastAPI + browser)"]
        Script["User Scripts"]
    end

    subgraph Dongle["ESP32-S3 Dongle"]
        Serial["USB CDC Serial"]
        HTTP["HTTP API"]
        WS["WebSocket"]
        BLE["BLE GATT"]
        CMD["CommandService"]
    end

    CLI --> SDK
    WB --> SDK
    Script --> SDK

    SDK -->|JSONL| Serial
    SDK -->|JSON| HTTP
    SDK -->|JSON| WS
    SDK -->|JSON| BLE

    Serial --> CMD
    HTTP --> CMD
    WS --> CMD
    BLE --> CMD
```

## Firmware Module Structure

```mermaid
graph TD
    main["main.cpp<br/>setup / loop"]

    main --> AppState["AppState<br/>Shared runtime state"]
    main --> CMD["CommandService<br/>JSON command dispatcher"]
    main --> Radio["RadioService<br/>nRF24L01+ driver"]
    main --> Lora["LoraService<br/>SX1262 driver, V2 only"]
    main --> Leds["StatusLeds<br/>Status, RX and TX lights"]
    main --> Web["WebService<br/>SoftAP, HTTP, WebSocket"]
    main --> BLE_S["BleService<br/>BLE UART transport"]
    main --> Bridge["BridgeService<br/>RF-to-WiFi/BLE forwarding"]
    main --> Settings["SettingsService<br/>NVS persistence"]
    main --> WebUi["WebUi<br/>Firmware browser dashboard"]

    CMD --> Radio
    CMD --> Lora
    CMD --> Settings
    CMD --> Bridge
    CMD --> AppState

    Bridge --> Web
    Bridge --> BLE_S

    Radio -->|RX packets| Bridge
    Lora -->|RX packets, TX done| Bridge
```

## Command Layer

All transports share one command request/response envelope:

```
Request:  {"cmd":"<name>", ...params}
Response: {"ok":true|false, "cmd":"<name>", "data":{...}, "error":null|{"code":"...","message":"..."}}
```

```mermaid
graph LR
    subgraph Transports
        S["USB Serial"]
        H["HTTP POST"]
        W["WebSocket"]
        B["BLE Write"]
    end

    subgraph CommandService
        Parse["Parse JSON"]
        Dispatch["Dispatch by cmd"]
        Reply["Build response"]
    end

    subgraph Services
        RF["nRF24 and LoRa:<br/>config / send / listen"]
        Addr["Address Management"]
        Br["Bridge Toggles"]
        Set["Settings CRUD"]
        Diag["Diagnostics / Identify"]
        Auth["Optional Token Auth"]
    end

    S --> Parse
    H --> Parse
    W --> Parse
    B --> Parse

    Parse --> Auth
    Auth --> Dispatch

    Dispatch --> RF
    Dispatch --> Addr
    Dispatch --> Br
    Dispatch --> Set
    Dispatch --> Diag

    RF --> Reply
    Addr --> Reply
    Br --> Reply
    Set --> Reply
    Diag --> Reply
```

## RF And Settings Services

```mermaid
graph TD
    subgraph Runtime
        RFConfig["RF Config<br/>channel, datarate, power, auto_ack"]
        Addresses["Pipe Addresses<br/>5-byte RX/TX"]
        BridgeState["Bridge State<br/>rf_to_wifi, rf_to_ble"]
        ListenState["Listen State<br/>start/stop"]
    end

    subgraph Persistence["NVS Persistence"]
        Save["settings_save"]
        Load["settings_get"]
        Reset["settings_reset"]
    end

    RFConfig -->|"settings_set"| Save
    Addresses -->|"settings_set"| Save
    BridgeState -->|"settings_set"| Save
    Save -->|reboot| Load
    Load --> RFConfig
    Load --> Addresses
    Load --> BridgeState
    Reset -->|"factory defaults"| Load
```

## Hardware

```mermaid
graph LR
    USB["USB-C<br/>data + 5 V"] --> FUSE["Fuse, surge and<br/>ESD protection"]
    FUSE --> BUCK["3.3 V, 2 A<br/>switching regulator"]
    BUCK --> ESP["ESP32-S3<br/>Wi-Fi, BLE, USB"]
    BUCK --> FB["Ferrite filter"] --> NRF
    FB --> LORA
    ESP -->|SPI 1| NRF["nRF24L01P module<br/>2.4 GHz, own antenna"]
    ESP -->|SPI 2| LORA["SX1262 module<br/>868/915 MHz"] --> SMA["SMA antenna"]
    ESP -->|I2C| QWIIC["Qwiic connector"]
    ESP --> IO["Buttons, lights,<br/>expansion header"]
```

Each radio has its own SPI bus, so one never waits for the other.

## Decisions

| Decision | Why |
| --- | --- |
| One JSON command set on every connection | The same script works over USB, HTTP, WebSocket and Bluetooth |
| `CommandService` knows nothing about transports | A new transport needs no new commands |
| LoRa sending does not block | A slow packet takes seconds; Wi-Fi and Bluetooth must go on |
| Pins in one file per board revision, checked against the layout | V1 shipped with a firmware that did not fit its board |
| Settings change at once but are stored only on `settings_save` | You can try things and get back by restarting |
