# -*- coding: utf-8 -*-
"""
6화 BLE 실습 ① — 스캔
노트북이 주변 BLE 기기를 훑어서 안경을 찾는다.
폰 블루투스를 꺼 둔 상태에서 안경을 켜고 실행.

준비:  pip install bleak      (Python 3.9+)
실행:  python ble_scan.py
"""
import asyncio
from bleak import BleakScanner

SCAN_SEC = 10  # 훑는 시간(초)


async def main():
    print(f"[스캔 시작] {SCAN_SEC}초 동안 주변 BLE 기기를 찾습니다...\n")

    # 광고 패킷까지 받아서 이름 · 신호세기(RSSI)를 함께 본다
    found = await BleakScanner.discover(timeout=SCAN_SEC, return_adv=True)

    # 신호 센 것부터 (가까운 게 위로)
    items = sorted(found.values(), key=lambda t: t[1].rssi, reverse=True)

    print(f"{'이름':<22} {'주소(address)':<20} {'RSSI':>5}")
    print("-" * 52)
    for dev, adv in items:
        name = adv.local_name or dev.name or "(이름 없음)"
        print(f"{name:<22} {dev.address:<20} {adv.rssi:>5}")

    print(f"\n[스캔 끝] 총 {len(items)}개 잡힘. 안경 이름/주소를 확인하세요.")
    print("→ 다음 단계: 안경 주소를 골라 '연결 + 창구 목록' 스크립트로 넘어갑니다.")


if __name__ == "__main__":
    asyncio.run(main())
