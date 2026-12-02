CLANG_FORMAT ?= clang-format-14
FORMAT_FILES := $(shell find src -path src/antlr -prune -o \
	\( -name '*.cpp' -o -name '*.h' \) -print)

compiler:
	cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_EXPORT_COMPILE_COMMANDS=ON
	cmake --build build --parallel

antlr:
	cd grammar && java -jar ../lib/antlr-4.13.1-complete.jar -Dlanguage=Cpp \
		-visitor -no-listener -o ../src/antlr SysYLexer.g4 SysYParser.g4

test:
	python3 test/integration/run-test.py

package:
	python3 tools/package.py

clean:
	@if [ -f build/CMakeCache.txt ]; then cmake --build build --target clean; fi

format:
	$(CLANG_FORMAT) -i $(FORMAT_FILES)

format-check:
	$(CLANG_FORMAT) --dry-run --Werror $(FORMAT_FILES)

.PHONY: compiler antlr test package clean format format-check
