import pytest

import config
from main import 분석하고_출력하기, 읽기, 정제


설정 = config.설정()


def 행(수치):
	return {
		설정["날짜열"]: "2026-12-11",
		설정["분류열"]: "테스트 분류",
		설정["수치열"]: 수치,
	}


def test_정상_유효한_행은_남는다():
	남김, 버림 = 정제([행("13")], 설정)

	assert 남김 == [("2026-12-11", "테스트 분류", 13)]
	assert sum(버림.values()) == 0


@pytest.mark.parametrize("수치", ["", None])
def test_예외_빈_수치는_버린다(수치):
	남김, 버림 = 정제([행(수치)], 설정)

	assert 남김 == []
	assert 버림["수치가 비어 있음"] == 1


def test_예외_숫자가_아닌_수치는_버린다():
	남김, 버림 = 정제([행("열세")], 설정)

	assert 남김 == []
	assert 버림["숫자가 아님"] == 1


@pytest.mark.parametrize(
	"수치, 남는가",
	[
		("0", True),
		("1", True),
		(str(설정["최댓값"] - 1), True),
		(str(설정["최댓값"]), True),
		(str(설정["최댓값"] + 1), False),
	],
)
def test_경계값_최댓값까지_유효하다(수치, 남는가):
	남김, 버림 = 정제([행(수치)], 설정)

	assert (len(남김) == 1) == 남는가
	assert 버림["범위 밖"] == (0 if 남는가 else 1)


def test_예외_없는_파일은_안내와_함께_종료한다(tmp_path):
	없는_파일 = tmp_path / "없는파일.csv"

	with pytest.raises(SystemExit, match="파일을 찾을 수 없습니다"):
		읽기(없는_파일)


def test_회귀_분석할_행이_없어도오류없이_안내한다(capsys):
	분석하고_출력하기([], 설정)

	assert "전체 평균: 분석할 행이 없습니다" in capsys.readouterr().out
