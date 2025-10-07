# WebSocket Specification: AlarmClock Embedded Edition

**Version**: 1.0.0
**Protocol**: WebSocket over HTTP
**Endpoint**: `ws://{device_ip}:8080/ws`

---

## Overview

WebSocket 連線用於即時同步裝置狀態與鬧鐘設定變更。任何在主螢幕或其他 Web 客戶端的變更都會透過 WebSocket 即時推送到所有連線的客戶端。

**設計原則**:
- **同步延遲 ≤ 500ms**（符合 FR-015）
- **自動重連機制**（客戶端斷線後自動嘗試重連）
- **狀態快照**（連線時立即推送完整狀態）
- **增量更新**（後續僅推送變更事件）

---

## Connection Lifecycle

### 1. 建立連線

**Client → Server**:
```
ws://192.168.1.100:8080/ws
```

**Server Response** (連線成功後立即推送完整狀態):
```json
{
  "type": "snapshot",
  "timestamp": "2025-10-07T15:30:00Z",
  "data": {
    "alarms": [
      {
        "id": "alarm-001",
        "time": "07:00",
        "repeat": "weekday",
        "enabled": true
      }
    ],
    "system_status": {
      "network_connected": true,
      "next_alarm": {
        "id": "alarm-001",
        "time": "07:00"
      },
      "alarm_triggering": false
    }
  }
}
```

### 2. 增量更新（事件推送）

當裝置或其他客戶端變更設定時，伺服器推送事件到所有連線的客戶端。

### 3. 連線關閉

**正常關閉**: Client 傳送 WebSocket Close frame
**異常斷線**: Server 偵測到連線中斷，記錄 log 並清理資源

---

## Message Format

所有訊息皆為 JSON 格式，包含以下欄位:

```json
{
  "type": "string",        // 訊息類型（必填）
  "timestamp": "string",   // ISO 8601 時間戳記（必填）
  "data": {}              // 訊息內容（必填）
}
```

---

## Server → Client Events

### snapshot（完整狀態快照）

連線建立時立即傳送，包含當前所有鬧鐘與系統狀態。

```json
{
  "type": "snapshot",
  "timestamp": "2025-10-07T15:30:00Z",
  "data": {
    "alarms": [ /* List[Alarm] */ ],
    "system_status": { /* SystemStatus */ }
  }
}
```

### alarm_created（鬧鐘新增）

```json
{
  "type": "alarm_created",
  "timestamp": "2025-10-07T15:31:00Z",
  "data": {
    "alarm": {
      "id": "alarm-002",
      "time": "08:00",
      "repeat": "daily",
      "enabled": true,
      "label": "早餐提醒"
    }
  }
}
```

### alarm_updated（鬧鐘更新）

```json
{
  "type": "alarm_updated",
  "timestamp": "2025-10-07T15:32:00Z",
  "data": {
    "alarm_id": "alarm-001",
    "changes": {
      "enabled": false,
      "label": "已停用"
    }
  }
}
```

### alarm_deleted（鬧鐘刪除）

```json
{
  "type": "alarm_deleted",
  "timestamp": "2025-10-07T15:33:00Z",
  "data": {
    "alarm_id": "alarm-001"
  }
}
```

### alarm_triggered（鬧鐘觸發）

```json
{
  "type": "alarm_triggered",
  "timestamp": "2025-10-07T07:00:00Z",
  "data": {
    "alarm_id": "alarm-001",
    "alarm_time": "07:00",
    "label": "工作日鬧鐘"
  }
}
```

### alarm_snoozed（鬧鐘貪睡）

```json
{
  "type": "alarm_snoozed",
  "timestamp": "2025-10-07T07:00:30Z",
  "data": {
    "alarm_id": "alarm-001",
    "next_trigger_time": "2025-10-07T07:05:00Z"
  }
}
```

### alarm_dismissed（鬧鐘關閉）

```json
{
  "type": "alarm_dismissed",
  "timestamp": "2025-10-07T07:01:00Z",
  "data": {
    "alarm_id": "alarm-001"
  }
}
```

### system_status_update（系統狀態更新）

定期推送（每 10 秒）或狀態變更時立即推送。

```json
{
  "type": "system_status_update",
  "timestamp": "2025-10-07T15:35:00Z",
  "data": {
    "changes": {
      "current_time": "2025-10-07T15:35:00Z",
      "network_connected": false
    }
  }
}
```

### audio_device_changed（音訊裝置變更）

```json
{
  "type": "audio_device_changed",
  "timestamp": "2025-10-07T15:40:00Z",
  "data": {
    "old_device": "Built-in Audio",
    "new_device": "USB Audio Device"
  }
}
```

### ntp_sync_completed（NTP 同步完成）

```json
{
  "type": "ntp_sync_completed",
  "timestamp": "2025-10-07T16:00:00Z",
  "data": {
    "success": true,
    "synced_time": "2025-10-07T16:00:00Z",
    "offset_seconds": 0.5
  }
}
```

---

## Client → Server Messages

### ping（心跳檢測）

客戶端可定期傳送 ping 確保連線存活（可選，通常由 WebSocket library 自動處理）。

```json
{
  "type": "ping",
  "timestamp": "2025-10-07T15:45:00Z"
}
```

**Server Response**:
```json
{
  "type": "pong",
  "timestamp": "2025-10-07T15:45:00Z"
}
```

### subscribe（訂閱特定事件，未來擴展用）

```json
{
  "type": "subscribe",
  "timestamp": "2025-10-07T15:30:00Z",
  "data": {
    "events": ["alarm_triggered", "alarm_snoozed"]
  }
}
```

---

## Error Handling

### server_error（伺服器錯誤）

```json
{
  "type": "server_error",
  "timestamp": "2025-10-07T15:50:00Z",
  "data": {
    "error": "Internal server error",
    "code": 500
  }
}
```

### rate_limit_exceeded（超過速率限制）

若客戶端傳送過多訊息，伺服器可關閉連線並傳送此訊息。

```json
{
  "type": "rate_limit_exceeded",
  "timestamp": "2025-10-07T15:55:00Z",
  "data": {
    "message": "Too many requests, connection closed"
  }
}
```

---

## Connection Limits

- **最大同時連線數**: 5（符合 SystemConfig.max_concurrent_web_clients）
- **超過限制時**: 新連線被拒絕,傳送 HTTP 503 Service Unavailable
- **閒置超時**: 無（連線可持續保持）
- **心跳間隔**: 30 秒（WebSocket library 自動處理）

---

## Security

- **本地區網限制**: 僅允許 192.168.x.x, 10.x.x.x, 172.16-31.x.x 連線
- **認證（可選）**: 若啟用 `web_auth_enabled`，需在連線時提供 HTTP Basic Auth
- **TLS（未實作）**: 目前僅支援 ws://（未加密），未來可擴展支援 wss://

---

## Client Implementation Guidelines

### JavaScript 範例

```javascript
const ws = new WebSocket('ws://192.168.1.100:8080/ws');

ws.onopen = () => {
  console.log('Connected to alarm clock');
};

ws.onmessage = (event) => {
  const message = JSON.parse(event.data);

  switch (message.type) {
    case 'snapshot':
      // 更新完整狀態
      updateUI(message.data);
      break;

    case 'alarm_created':
      // 新增鬧鐘到 UI
      addAlarmToList(message.data.alarm);
      break;

    case 'alarm_updated':
      // 更新鬧鐘顯示
      updateAlarm(message.data.alarm_id, message.data.changes);
      break;

    case 'alarm_triggered':
      // 顯示通知「鬧鐘正在響」
      showNotification(`鬧鐘 ${message.data.label} 正在響`);
      break;

    default:
      console.log('Unknown message type:', message.type);
  }
};

ws.onerror = (error) => {
  console.error('WebSocket error:', error);
};

ws.onclose = () => {
  console.log('Disconnected, reconnecting in 3 seconds...');
  setTimeout(() => {
    // 自動重連
    connectWebSocket();
  }, 3000);
};

// 傳送 ping
setInterval(() => {
  if (ws.readyState === WebSocket.OPEN) {
    ws.send(JSON.stringify({
      type: 'ping',
      timestamp: new Date().toISOString()
    }));
  }
}, 30000);
```

---

## Testing

### Manual Testing with `websocat`

```bash
# 安裝 websocat
cargo install websocat

# 連線到 WebSocket
websocat ws://192.168.1.100:8080/ws

# 等待接收 snapshot 訊息
# 手動在主螢幕新增鬧鐘,應立即收到 alarm_created 事件
```

### Contract Testing

使用 pytest + websockets library 測試:

```python
import pytest
import asyncio
import websockets
import json

@pytest.mark.asyncio
async def test_websocket_snapshot():
    async with websockets.connect('ws://localhost:8080/ws') as ws:
        # 應立即收到 snapshot
        message = await ws.recv()
        data = json.loads(message)
        assert data['type'] == 'snapshot'
        assert 'alarms' in data['data']
        assert 'system_status' in data['data']

@pytest.mark.asyncio
async def test_alarm_created_event():
    async with websockets.connect('ws://localhost:8080/ws') as ws:
        await ws.recv()  # 略過 snapshot

        # 透過 REST API 建立鬧鐘
        # ...

        # 應收到 alarm_created 事件
        message = await ws.recv()
        data = json.loads(message)
        assert data['type'] == 'alarm_created'
```

---

## Performance Requirements

- **連線建立延遲**: ≤ 100ms
- **訊息推送延遲**: ≤ 500ms（從事件發生到所有客戶端收到）
- **記憶體占用**: 每個連線 ≤ 1MB
- **CPU 占用**: 推送事件時 CPU 峰值 ≤ 20%

---

## Future Extensions

- **選擇性訂閱**: 客戶端可選擇只訂閱特定事件（減少流量）
- **壓縮**: 支援 permessage-deflate 壓縮（減少頻寬）
- **TLS**: 支援 wss:// 加密連線
- **多裝置同步**: 支援多台鬧鐘裝置間的狀態同步
