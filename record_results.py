"""실제로 실행한 stdout을 Markdown 기록에 저장한다. 외부 패키지 불필요."""

from datetime import datetime
from pathlib import Path
import platform
import subprocess
import sys


ROOT = Path(__file__).resolve().parent


def capture(choice):
    """실패한 예제는 기록하지 않고 즉시 오류로 종료한다."""
    process = subprocess.run(
        [sys.executable, "-X", "utf8", "demos.py", choice],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True,
    )
    if process.stderr:
        raise RuntimeError(process.stderr)
    return process.stdout


def block(choice, output):
    return f"```console\npython demos.py {choice}\n```\n\n```text\n{output}```\n"


def record():
    docs = ROOT / "docs"
    docs.mkdir(exist_ok=True)
    # 각 호출은 독립된 실제 프로세스다. stdout 자체는 수정하지 않는다.
    linked = capture("linked-list")
    collision = capture("collision")
    resized = capture("resize")
    heap = capture("heap")
    cli = capture("cli")
    bonus = capture("bonus")
    environment = f"실행일: {datetime.now().date().isoformat()} · Python {platform.python_version()} · {platform.system()}"

    verification = f"""# 자료구조 동작 확인 기록

{environment}

## 양방향 연결: 가운데 삭제와 이동

{block('linked-list', linked)}
## 같은 버킷의 두 키와 삭제 후 조회

{block('collision', collision)}
## 0.75 경계, 값 갱신, 버킷 확장 후 전체 조회

{block('resize', resized)}
## 다섯 쌍의 최소 힙 반환 순서

{block('heap', heap)}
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
"""
    (docs / "verification.md").write_text(verification, encoding="utf-8")

    cli_record = f"""# 명령어와 오류 출력 기록

{environment}

입력 함수만 고정된 명령 목록으로 바꾸어 실제 `main.run()`을 실행했다. 예제 입력 함수가 프롬프트와 입력 내용을 함께 출력하며, 명령의 응답은 프로그램이 직접 출력한다. 아래 블록은 예제 프로세스의 표준 출력 원문이다.

{block('cli', cli)}
`SET`, `GET`, `DEL`, `EXISTS`, `DBSIZE`, `KEYS` 여섯 명령을 모두 확인한다. 같은 키 갱신 후 DBSIZE는 1이다. 삭제 후 조회·삭제·존재 확인은 각각 `(nil)`, `(integer) 0`, `(integer) 0`이다. `PiNg`는 미지원 명령, `SeT only_key`와 `KEYS *`는 인자 개수 오류이며 입력 대소문자가 유지된다.

실제 대화 입력으로도 확인하려면 `python main.py`를 실행하고 위 명령을 순서대로 입력한다. 자동 테스트에서도 `main.py`를 별도 프로세스로 실행해 `quit`, `exit`, EOF 종료를 검증한다.
"""
    (docs / "cli.md").write_text(cli_record, encoding="utf-8")

    bonus_record = f"""# 보너스 과제 4종

{environment}

설계 판단에 관한 문장은 AI 초안이다. 실행 후 선택 근거를 자신의 말로 다듬는다.

## 1. 동적 배열

`dynamic_array.py`의 `DynamicArray`는 `[None] * 용량`으로 공간을 만들고 실제 길이를 따로 관리한다. `append()`는 공간이 가득 찼을 때만 두 배 배열을 만들어 기존 값을 인덱스로 복사한다. `pop()`은 마지막 값을 꺼내고 참조를 비우며 `array[i] = value`로 값을 바꾼다. 음수 인덱스도 지원한다. 자동 축소는 하지 않는다.

인덱스 조회·변경과 끝 제거는 O(1), 끝 추가는 분할상환 O(1), 확장이 필요한 한 번의 추가는 O(n)이다. `MinHeap`의 저장 공간으로 실제 사용했다. 해시맵은 확장 후 인덱스를 다시 계산하지만, 동적 배열은 기존 인덱스를 유지하며 복사한다.

## 2. 스택·큐·덱 조사 및 덱 구현

| 구조 | 추가하는 곳 | 제거하는 곳 | 순서 / 대표 쓰임 |
| --- | --- | --- | --- |
| 스택 | 한쪽 끝 | 같은 끝 | LIFO, 되돌아가기·깊이 우선 탐색 |
| 큐 | 뒤 | 앞 | FIFO, 대기 작업·너비 우선 탐색 |
| 덱 | 앞과 뒤 | 앞과 뒤 | 양쪽 끝 접근, 스택과 큐의 동작 모두 표현 |

Python 공식 문서는 스택을 LIFO, 큐를 FIFO로 설명한다. 또한 일반 리스트의 앞 제거는 나머지 원소를 이동시켜야 하므로 느리며, 덱은 양끝 추가·제거에 적합하다고 설명한다.

조사 출처: [Python 3.12 공식 튜토리얼: 스택·큐](https://docs.python.org/3.12/tutorial/datastructures.html#using-lists-as-stacks), [Python 3.12 공식 문서: deque](https://docs.python.org/3.12/library/collections.html#deque-objects). 문서만 참고했으며 표준 라이브러리 덱은 가져오지 않았다.

선택 근거 초안: `LinkedList`가 이미 앞뒤 연결을 관리하므로 이를 감싼 `Deque`에서 양쪽 끝 연산을 모두 O(1)에 제공할 수 있다. `BinaryTree`의 깊이 우선 순회에서는 덱의 뒤를 스택처럼, 레벨 순회에서는 앞 제거·뒤 추가를 큐처럼 사용했다. 하나의 구현으로 두 순서를 표현할 수 있어 덱을 선택했다. 한계는 노드별 참조와 객체의 메모리 비용, 배열보다 떨어지는 메모리 지역성, 중간 위치 탐색 O(n)이다. 중간 인덱스 접근 API는 제공하지 않는다.

## 3. 이진 트리와 순회

`binary_tree.py`에서 노드마다 왼쪽·오른쪽 자식을 직접 연결한다. 전위는 루트-왼쪽-오른쪽, 중위는 왼쪽-루트-오른쪽, 후위는 왼쪽-오른쪽-루트, 레벨 순회는 깊이 순서다. 재귀 대신 직접 만든 덱을 사용하므로 편향 트리에서도 Python 재귀 깊이 제한에 걸리지 않는다.

예제의 연결은 아래와 같다. 노드에는 왼쪽과 오른쪽 자식이 순서대로 연결된다.

```mermaid
flowchart TD
    A --> B
    A --> C
    B --> D
    B --> E
    C --> F
    C --> G
```

모든 순회는 O(n) 시간이다. 반환 리스트에 O(n) 공간이 필요하며, 작업용 덱은 깊이 우선 순회 O(h), 레벨 순회 O(w) 공간을 사용한다. h는 높이, w는 최대 너비다.

힙도 이진 트리이지만 마지막 층을 왼쪽부터 채우는 완전 이진 트리다. 배열 인덱스 i의 자식을 2i+1, 2i+2로 계산할 수 있어 노드 포인터 없이 표현한다. 부모 우선순위가 자식 이하라는 성질을 유지한다. 최소 확인은 O(1), 제거는 O(log n), 삽입은 분할상환 O(log n)이다. 직접 만든 배열이 커지는 한 번의 삽입은 O(n)이 될 수 있다.

## 4. 이진 탐색 트리

`binary_search_tree.py`는 비교로 삽입 위치와 탐색 경로를 정한다. 중복 값은 추가하지 않는다. 삭제 시 자식이 없으면 연결을 끊고, 하나면 그 자식으로 잇고, 둘이면 오른쪽 서브트리의 최솟값인 중위 후계자를 옮긴 뒤 후계자 노드를 제거한다. 모두 반복문으로 처리한다.

동일한 1~7을 넣어도 삽입 순서에 따라 아래처럼 달라진다. 실행 출력의 `(값, 왼쪽 자식, 오른쪽 자식)` 행으로도 확인할 수 있다.

| 삽입 순서 | 루트 | 연결 모양 | 높이 (간선 수) |
| --- | --- | --- | --- |
| 4, 2, 6, 1, 3, 5, 7 | 4 | 4 아래 2·6, 그 아래 1·3·5·7 | 2 |
| 1, 2, 3, 4, 5, 6, 7 | 1 | 각 노드에 바로 다음 숫자의 오른쪽 자식만 있음 | 6 |

중위 순회 결과는 둘 다 정렬된다. 연산 시간은 O(h)이며, 균형에 가까우면 O(log n), 한쪽으로 편향되면 O(n)이다. 자동 균형 조정은 구현하지 않았다. 실행 예제에서는 리프 1, 자식이 하나인 2, 자식이 둘인 루트 4를 차례로 삭제한다.

## 실제 실행 출력

{block('bonus', bonus)}

AI 도움: 자료구조·예제·설명 초안 작성에 AI를 사용했고, 출력은 이 환경에서 실행해 기록했다.
"""
    (docs / "bonus.md").write_text(bonus_record, encoding="utf-8")
    print("Recorded docs/verification.md, docs/cli.md, docs/bonus.md")
    print(environment)


if __name__ == "__main__":
    record()
