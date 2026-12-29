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
import sys
import asyncio
from bleak import BleakClient

ADDR_DEFAULT = "C6:01:01:01:B5:41"                  # CY03-B541
CMD_CHAR = "0000aa13-0000-1000-8000-00805f9b34fb"   # 명령 창구(쓰기)
ACK_CHAR = "0000aa14-0000-1000-8000-00805f9b34fb"   # 응답 알림
PHOTO = bytes.fromhex("ab550003223052")             # 사진 찍기


def on_notify(_sender, data):
    print(f"   ← 안경 응답: {data.hex(' ').upper()}")


async def run(addr):
    client = BleakClient(addr)
    try:
        print(f"[연결 시도] {addr} ...")
        await asyncio.wait_for(client.connect(), timeout=15)
        print(f"[연결됨] {client.is_connected}")
        await asyncio.sleep(0.5)

        try:
            await asyncio.wait_for(client.start_notify(ACK_CHAR, on_notify), timeout=8)
            print("[알림 켬] 0xAA14 — 안경 응답 대기")
        except Exception as e:
            print(f"[알림 못 켬, 계속 진행] {e}")

        print(f"[명령 쓰기] → 0xAA13 : {PHOTO.hex(' ').upper()}   (사진 찍기)")
        try:
            await asyncio.wait_for(
                client.write_gatt_char(CMD_CHAR, PHOTO, response=True), timeout=8)
            print("[쓰기 완료] 찰칵 — 3초간 응답 기다립니다")
        except asyncio.TimeoutError:
            print("[응답 지연] 명령은 보냈습니다. 응답 계속 기다리는 중...")

        await asyncio.sleep(3)
    finally:
        # 무슨 일이 있어도 연결을 끊는다 (안경이 물고 멈추는 것 방지)
        try:
            await asyncio.wait_for(client.disconnect(), timeout=8)
        except Exception:
            pass
        print("[연결 해제] 끝")


async def main():
    addr = sys.argv[1] if len(sys.argv) > 1 else ADDR_DEFAULT
    try:
        await asyncio.wait_for(run(addr), timeout=45)
    except asyncio.TimeoutError:
        print("[전체 타임아웃] 안경을 껐다 켜고 다시 돌리세요.")


if __name__ == "__main__":
    asyncio.run(main())
