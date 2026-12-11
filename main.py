"""실행: python main.py. 종료: exit, quit 또는 입력 스트림 종료."""

from hash_map import HashMap


def quote(value):
    """문자열을 큰따옴표로 표시하고 내부 따옴표·역슬래시를 이스케이프한다."""
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


class CommandProcessor:
    """입력 파싱·개수 검사·반환 형식을 저장 구조와 분리한다."""

    def __init__(self, store=None):
        self.store = HashMap() if store is None else store

    def execute(self, line):
        """빈 입력은 빈 문자열, 종료 요청은 None, 나머지는 출력 문자열."""
        tokens = line.split()
        if len(tokens) == 0:
            return ""
        original = tokens[0]
        command = original.upper()
        if command == "SET":
            expected = 2
        elif command == "GET" or command == "DEL" or command == "EXISTS":
            expected = 1
        elif command == "DBSIZE" or command == "KEYS" or command == "EXIT" or command == "QUIT":
            expected = 0
        else:
            return f"(error) ERR unknown command '{original}'"
        if len(tokens) - 1 != expected:
            return f"(error) ERR wrong number of arguments for '{original}' command"
        if command == "EXIT" or command == "QUIT":
            return None
        if command == "SET":
            self.store.set(tokens[1], tokens[2])
            return "OK"
        if command == "GET":
            value = self.store.get(tokens[1])
            return "(nil)" if value is None else quote(value)
        if command == "DEL":
            return f"(integer) {int(self.store.delete(tokens[1]))}"
        if command == "EXISTS":
            return f"(integer) {int(self.store.exists(tokens[1]))}"
        if command == "DBSIZE":
            return f"(integer) {len(self.store)}"
        keys = self.store.keys()
        if len(keys) == 0:
            return "(empty array)"
        lines = []
        for index in range(len(keys)):
            lines.append(f"{index + 1}. {quote(keys[index])}")
        return "\n".join(lines)


def run():
    processor = CommandProcessor()
    while True:
        try:
            line = input("mini-redis> ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        response = processor.execute(line)
        if response is None:
            break
        if response:
            print(response)


if __name__ == "__main__":
    run()
