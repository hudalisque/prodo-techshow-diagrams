# -*- coding: utf-8 -*-
"""
6화 BLE 실습 ② — 연결 + 창구 목록
스캔에서 찾은 안경 주소로 연결해, 안경이 가진 창구(서비스·특성)를 전부 뽑는다.

준비:  pip install bleak
실행:  python ble_connect.py <안경주소>
예:    python ble_connect.py AA:BB:CC:DD:EE:FF
"""
# sys : 실행할 때 붙인 인자(안경 주소)를 읽는 데 쓴다
import sys
# asyncio : 파이썬 기본 비동기 라이브러리. bleak 의 함수는 전부 비동기(await)로 부른다.
import asyncio
# BleakClient : bleak 의 연결 객체. 노트북이 Central(GATT 클라이언트)이 되어 안경에 붙는다.
from bleak import BleakClient


def prop_kr(props):
    # 특성의 권한 이름(영문)을 한글로 바꿔 쉼표로 잇는다
    # 영문 권한 이름 → 한글 대응표
    m = {"read": "읽기", "write": "쓰기",
         "write-without-response": "응답없는쓰기",
         "notify": "알림", "indicate": "지시"}
    # 표에 없는 권한은 영문 그대로 둔다
    return ",".join(m.get(p, p) for p in props)


async def main(addr):
    # 어느 주소로 붙는지 찍는다
    print(f"[연결 시도] {addr} ...")
    # async with : 블록에 들어갈 때 연결하고, 블록을 나갈 때 자동으로 연결을 끊는다
    async with BleakClient(addr) as client:
        # 연결 여부(True/False)
        print(f"[연결됨] {client.is_connected}\n")
        # 안경이 가진 서비스(기능 묶음)를 하나씩
        for svc in client.services:
            # 서비스 번호(UUID)와 핸들(안경 안의 줄 번호)
            print(f"■ 서비스  {svc.uuid}   (핸들 {svc.handle})")
            # 그 서비스 안의 특성(창구)을 하나씩
            for ch in svc.characteristics:
                # 특성 번호(UUID). 16비트 = 표준 번호, 128비트 = 제조사 번호
                print(f"   └ 특성 {ch.uuid}")
                # 값 핸들(실제로 읽고 쓰는 줄 번호)과 권한(읽기·쓰기·알림 등)
                print(f"        값핸들 {ch.handle}   권한[{prop_kr(ch.properties)}]")
        # 끝 안내: 이 목록에서 무엇을 찾아야 하는지
        print("\n[끝] 쓰기 가능한 '명령 창구'를 찾으세요.")
        print("  → 제조사 128비트 UUID + 권한에 '쓰기'(또는 응답없는쓰기)가 있는 특성")


# 이 파일을 직접 실행했을 때만 아래를 돌린다
if __name__ == "__main__":
    # 안경 주소를 안 붙였으면 사용법을 찍고 끝낸다
    if len(sys.argv) < 2:
        print("사용법: python ble_connect.py <안경주소>")
        sys.exit(1)
    # 첫 번째 인자(안경 주소)로 main() 을 끝날 때까지 실행
    asyncio.run(main(sys.argv[1]))
