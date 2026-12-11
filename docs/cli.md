# 명령어와 오류 출력 기록

실행일: 2026-12-11 · Python 3.12.16 · Windows

입력 함수만 고정된 명령 목록으로 바꾸어 실제 `main.run()`을 실행했다. 예제 입력 함수가 프롬프트와 입력 내용을 함께 출력하며, 명령의 응답은 프로그램이 직접 출력한다. 아래 블록은 예제 프로세스의 표준 출력 원문이다.

```console
python demos.py cli
```

```text
mini-redis> KEYS
(empty array)
mini-redis> SET name Alice
OK
mini-redis> GET name
"Alice"
mini-redis> sEt name Bob
OK
mini-redis> DBSIZE
(integer) 1
mini-redis> EXISTS name
(integer) 1
mini-redis> KEYS
1. "name"
mini-redis> DEL name
(integer) 1
mini-redis> GET name
(nil)
mini-redis> DEL name
(integer) 0
mini-redis> EXISTS name
(integer) 0
mini-redis> DBSIZE
(integer) 0
mini-redis> KEYS
(empty array)
mini-redis> PiNg
(error) ERR unknown command 'PiNg'
mini-redis> SeT only_key
(error) ERR wrong number of arguments for 'SeT' command
mini-redis> KEYS *
(error) ERR wrong number of arguments for 'KEYS' command
mini-redis> quit
```

`SET`, `GET`, `DEL`, `EXISTS`, `DBSIZE`, `KEYS` 여섯 명령을 모두 확인한다. 같은 키 갱신 후 DBSIZE는 1이다. 삭제 후 조회·삭제·존재 확인은 각각 `(nil)`, `(integer) 0`, `(integer) 0`이다. `PiNg`는 미지원 명령, `SeT only_key`와 `KEYS *`는 인자 개수 오류이며 입력 대소문자가 유지된다.

실제 대화 입력으로도 확인하려면 `python main.py`를 실행하고 위 명령을 순서대로 입력한다. 자동 테스트에서도 `main.py`를 별도 프로세스로 실행해 `quit`, `exit`, EOF 종료를 검증한다.
