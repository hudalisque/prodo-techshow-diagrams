# -*- coding: utf-8 -*-
"""
6화 BLE 실습 ② — 연결 + 창구 목록
스캔에서 찾은 안경 주소로 연결해, 안경이 가진 창구(서비스·특성)를 전부 뽑는다.

준비:  pip install bleak
실행:  python ble_connect.py <안경주소>
예:    python ble_connect.py AA:BB:CC:DD:EE:FF
"""
import sys
import asyncio
from bleak import BleakClient


def prop_kr(props):
    m = {"read": "읽기", "write": "쓰기",
         "write-without-response": "응답없는쓰기",
         "notify": "알림", "indicate": "지시"}
    return ",".join(m.get(p, p) for p in props)


async def main(addr):
    print(f"[연결 시도] {addr} ...")
    async with BleakClient(addr) as client:
        print(f"[연결됨] {client.is_connected}\n")
        for svc in client.services:
            print(f"■ 서비스  {svc.uuid}   (핸들 {svc.handle})")
            for ch in svc.characteristics:
                print(f"   └ 특성 {ch.uuid}")
                print(f"        값핸들 {ch.handle}   권한[{prop_kr(ch.properties)}]")
        print("\n[끝] 쓰기 가능한 '명령 창구'를 찾으세요.")
        print("  → 제조사 128비트 UUID + 권한에 '쓰기'(또는 응답없는쓰기)가 있는 특성")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("사용법: python ble_connect.py <안경주소>")
        sys.exit(1)
    asyncio.run(main(sys.argv[1]))
