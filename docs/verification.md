# 자료구조 동작 확인 기록

실행일: 2026-12-11 · Python 3.12.16 · Windows

## 양방향 연결: 가운데 삭제와 이동

```console
python demos.py linked-list
```

```text
initial: ['A', 'B', 'C', 'D', 'E']
delete C: forward= ['A', 'B', 'D', 'E'] reverse= ['E', 'D', 'B', 'A']
move D:   forward= ['D', 'A', 'B', 'E'] reverse= ['E', 'B', 'A', 'D']
```

## 같은 버킷의 두 키와 삭제 후 조회

```console
python demos.py collision
```

```text
buckets=8; key-0 index=2; key-8 index=2
GET key-0=first; GET key-8=second
DEL key-0=True; GET key-8=second; size=1
```

## 0.75 경계, 값 갱신, 버킷 확장 후 전체 조회

```console
python demos.py resize
```

```text
before: buckets=8, size=6, load=0.75
overwrite k5: buckets=8, size=6, GET=updated
after: buckets=16, size=7, load=0.4375
GET all: [('k0', 'v0'), ('k1', 'v1'), ('k2', 'v2'), ('k3', 'v3'), ('k4', 'v4'), ('k5', 'updated'), ('k6', 'v6')]
```

## 다섯 쌍의 최소 힙 반환 순서

```console
python demos.py heap
```

```text
push: [(5, 'E'), (1, 'A'), (4, 'D'), (2, 'B'), (3, 'C')]
peek: (1, 'A') size: 5
pop all: [(1, 'A'), (2, 'B'), (3, 'C'), (4, 'D'), (5, 'E')] size: 0
```

## 설계 이유 및 시간 복잡도 — 본인 표현으로 수정할 초안

해시는 `h = (h*31 + ord(문자)) & 0xFFFFFFFFFFFFFFFF`로 문자 순서를 반영하고 정수 크기를 제한한다. 31은 기본 용량 8에서 두 배씩 늘어나는 버킷 수와 공약수가 없는 작은 홀수여서 누적 계수로 선택했다. `h % 버킷수`로 인덱스를 정한다. 균등 분산을 보장하지 않으므로 충돌은 이중 연결 리스트로 처리하고 키를 직접 비교한다. 노드를 찾은 뒤 삭제·이동은 이웃 참조만 고쳐 O(1)이다.

`n`은 키 수, `m`은 버킷 수다. 아래는 키 길이를 상수로 보고 해시가 고르게 분산된다는 가정이다.

| 연산 | 평균 / 분할상환 | 최악 |
| --- | --- | --- |
| 저장 SET | 분할상환 O(1) | 충돌 탐색 O(n), 확장 포함 O(m+n) |
| 조회 GET / EXISTS | O(1+n/m) | O(n) |
| 삭제 DEL | O(1+n/m) | O(n); 노드 제거 자체는 O(1) |
| 버킷 확장 1회 | O(m+n) | O(m+n) |
| 모든 키 KEYS | O(m+n) | O(m+n) |

키 길이 최대 `L`까지 고려하면 키 연산은 해시·문자열 비교 비용이 추가되어 평균 O(L(1+n/m)), 최악 O(nL)이고, 확장은 O(m+n+전체 키 길이)다. 키 길이가 고정이면 확장 시점의 m은 n에 비례해 O(n)으로 줄여 쓸 수 있다. 삭제 후 버킷을 줄이지 않으므로 KEYS를 항상 O(n)이라고 할 수는 없다. CLI의 키 문자열 출력 비용은 출력 문자 수만큼 추가된다.

AI 도움: 구현·검증 코드와 설명 초안에 AI를 사용했으며, 위 출력은 이 환경에서 실제 실행해 기록했다.
