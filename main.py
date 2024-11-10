import snooplog


@snooplog.snoop
def sum(a, b):
    return a + b


def main():
    sum(1, 2)


if __name__ == "__main__":
    main()
