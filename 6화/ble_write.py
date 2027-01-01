# -*- coding: utf-8 -*-
"""
6화 BLE 실습 ③ — 사진 찍기 명령 쓰기 (재현용: 타임아웃 + 연결 해제 강화)
4화에서 잡은 명령 프레임을 안경의 명령 창구(0xAA13)에 그대로 쓴다.

핵심 보강:
 - 각 단계에 타임아웃을 걸어, 응답이 안 와도 멈추지 않고 넘어간다.
 - 끝날 때 반드시 연결을 끊는다(안경이 연결을 문 채 멈추는 것 방지 → 몇 번이고 재현).

사진 찍기 : AB 55 00 03 22 30 52   (명령 22 / 데이터 30 / 체크섬 52)
사진 찍음 : AC 55 00 03 22 01 23

실행:  python ble_write.py              (안경 주소 기본값 사용)
   또는 python ble_write.py <안경주소>
"""
# sys : 실행할 때 붙인 인자(안경 주소)를 읽는 데 쓴다
import sys
# asyncio : 파이썬 기본 비동기 라이브러리. 타임아웃(wait_for)과 대기(sleep)도 여기서 쓴다.
import asyncio
# BleakClient : bleak 의 연결 객체. 노트북이 Central(GATT 클라이언트)이 되어 안경에 붙는다.
from bleak import BleakClient

# ※ 아래 ADDR_DEFAULT 는 촬영에 쓴 안경의 주소입니다. 주소는 안경마다 다릅니다.
#    그대로 실행하면 연결되지 않으니, 먼저 ble_scan.py 로 자기 안경 주소를 찾아
#    ① python ble_write.py <안경주소> 로 실행하거나
#    ② 아래 값을 자기 안경 주소로 바꿔 쓰세요.
ADDR_DEFAULT = "C6:01:01:01:B5:41"                  # CY03-B541 (촬영에 쓴 안경)
# 아래 두 번호는 ble_connect.py 의 창구 목록에서 찾은 특성(UUID)이다.
# 16비트 번호 AA13 · AA14 를 블루투스 기본 틀(0000xxxx-0000-1000-8000-00805f9b34fb)에 끼운 모양.
CMD_CHAR = "0000aa13-0000-1000-8000-00805f9b34fb"   # 명령 창구(쓰기)
ACK_CHAR = "0000aa14-0000-1000-8000-00805f9b34fb"   # 응답 알림
# 보낼 7바이트: AB 55(머리) · 00 03(뒤에 3바이트) · 22(명령) · 30(데이터) · 52(체크섬 = 22+30)
PHOTO = bytes.fromhex("ab550003223052")             # 사진 찍기


def on_notify(_sender, data):
    # 안경이 알림(Notify)으로 보낸 바이트를 받을 때마다 불린다
    # 받은 바이트를 16진수 대문자로 띄어 찍는다 (예: AC 55 00 03 22 01 23 = 사진 찍음)
    print(f"   ← 안경 응답: {data.hex(' ').upper()}")


async def run(addr):
    # 연결 객체만 만든다(아직 연결 전)
    client = BleakClient(addr)
    try:
        # ── 1. 연결 ──
        print(f"[연결 시도] {addr} ...")
        # 15초 안에 연결되지 않으면 TimeoutError 로 빠져나간다
        await asyncio.wait_for(client.connect(), timeout=15)
        # 연결 여부(True/False)
        print(f"[연결됨] {client.is_connected}")
        # 연결 직후 안경이 준비될 시간을 0.5초 준다
        await asyncio.sleep(0.5)

        # ── 2. 응답 알림 켜기 ──
        try:
            # 응답 창구(0xAA14)의 알림을 켠다. 이후 안경이 보내는 값은 on_notify 로 들어온다
            await asyncio.wait_for(client.start_notify(ACK_CHAR, on_notify), timeout=8)
            print("[알림 켬] 0xAA14 — 안경 응답 대기")
        except Exception as e:
            # 알림을 못 켜도 명령은 보낼 수 있으므로 멈추지 않는다
            print(f"[알림 못 켬, 계속 진행] {e}")

        # ── 3. 명령 쓰기 ──
        print(f"[명령 쓰기] → 0xAA13 : {PHOTO.hex(' ').upper()}   (사진 찍기)")
        try:
            # 명령 창구(0xAA13)에 7바이트를 쓴다. response=True = Write Request(ATT 0x12),
            # 안경의 쓰기 응답을 8초까지 기다린다
            await asyncio.wait_for(
                client.write_gatt_char(CMD_CHAR, PHOTO, response=True), timeout=8)
            print("[쓰기 완료] 찰칵 — 3초간 응답 기다립니다")
        except asyncio.TimeoutError:
            # 쓰기 응답이 늦어도 명령 자체는 나갔으므로 계속 간다
            print("[응답 지연] 명령은 보냈습니다. 응답 계속 기다리는 중...")

        # 안경의 「사진 찍음」 알림이 올 시간을 3초 준다
        await asyncio.sleep(3)
    finally:
        # 무슨 일이 있어도 연결을 끊는다 (안경이 물고 멈추는 것 방지)
        try:
            # 연결 해제도 8초까지만 기다린다
            await asyncio.wait_for(client.disconnect(), timeout=8)
        except Exception:
            # 이미 끊겼거나 해제가 실패해도 그냥 넘어간다
            pass
        print("[연결 해제] 끝")


async def main():
    # 실행할 때 주소를 붙였으면 그 주소, 안 붙였으면 기본값(ADDR_DEFAULT)
    addr = sys.argv[1] if len(sys.argv) > 1 else ADDR_DEFAULT
    try:
        # 전체 과정을 45초로 묶는다. 넘으면 아래 안내를 찍고 끝낸다
        await asyncio.wait_for(run(addr), timeout=45)
    except asyncio.TimeoutError:
        print("[전체 타임아웃] 안경을 껐다 켜고 다시 돌리세요.")


# 이 파일을 직접 실행했을 때만 main() 을 돌린다
if __name__ == "__main__":
    # 비동기 함수 main() 을 끝날 때까지 실행
    asyncio.run(main())
