# -*- coding: utf-8 -*-
"""
6화 BLE 실습 ① — 스캔
노트북이 주변 BLE 기기를 훑어서 안경을 찾는다.
폰 블루투스를 꺼 둔 상태에서 안경을 켜고 실행.

준비:  pip install bleak      (Python 3.9+)
실행:  python ble_scan.py
"""
# asyncio : 파이썬 기본 비동기 라이브러리. bleak 의 함수는 전부 비동기(await)로 부른다.
import asyncio
# BleakScanner : bleak 의 스캐너. 주변 BLE 기기가 뿌리는 광고(Advertising) 패킷을 듣는다.
from bleak import BleakScanner

SCAN_SEC = 10  # 훑는 시간(초)


async def main():
    # 시작 안내를 화면에 찍는다
    print(f"[스캔 시작] {SCAN_SEC}초 동안 주변 BLE 기기를 찾습니다...\n")

    # 광고 패킷까지 받아서 이름 · 신호세기(RSSI)를 함께 본다
    # return_adv=True 이면 결과가 {주소: (기기, 광고 데이터)} 꼴의 사전으로 온다
    found = await BleakScanner.discover(timeout=SCAN_SEC, return_adv=True)

    # 신호 센 것부터 (가까운 게 위로)
    # t[1] = 광고 데이터, rssi = 신호세기(dBm). 0 에 가까울수록 세다(가깝다)
    items = sorted(found.values(), key=lambda t: t[1].rssi, reverse=True)

    # 표 머리글: 이름 / 주소 / 신호세기
    print(f"{'이름':<22} {'주소(address)':<20} {'RSSI':>5}")
    # 머리글 아래 구분선
    print("-" * 52)
    # 찾은 기기를 한 줄씩 찍는다
    for dev, adv in items:
        # 이름은 광고 패킷의 이름 → 기기 이름 순으로 쓰고, 둘 다 없으면 "(이름 없음)"
        name = adv.local_name or dev.name or "(이름 없음)"
        # 이름 · 주소(다음 단계에서 쓸 값) · 신호세기
        print(f"{name:<22} {dev.address:<20} {adv.rssi:>5}")

    # 끝 안내: 몇 개 잡혔는지와 다음 단계
    print(f"\n[스캔 끝] 총 {len(items)}개 잡힘. 안경 이름/주소를 확인하세요.")
    print("→ 다음 단계: 안경 주소를 골라 '연결 + 창구 목록' 스크립트로 넘어갑니다.")


# 이 파일을 직접 실행했을 때만 main() 을 돌린다
if __name__ == "__main__":
    # 비동기 함수 main() 을 끝날 때까지 실행
    asyncio.run(main())
