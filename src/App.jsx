import { useMemo, useState } from 'react'
import './App.css'

const initialForm = {
  name: '',
  totalClasses: 15,
  attendedClasses: 0,
  absentClasses: 0,
  attendanceWeightPercent: 40,
  testWeightPercent: 60,
  testRawScore: 0,
  testFullMarks: 100,
  passingScore: 60,
}

const sampleCourses = [
  {
    id: crypto.randomUUID(),
    name: '英語コミュニケーション',
    totalClasses: 8,
    attendedClasses: 8,
    absentClasses: 0,
    attendanceWeightPercent: 40,
    testWeightPercent: 60,
    testRawScore: 80,
    testFullMarks: 100,
    passingScore: 60,
  },
]

function toNumber(value) {
  return Number(value) || 0
}

function roundScore(value) {
  return Math.round(value * 10) / 10
}

function calculateGrade(course) {
  const totalClasses = Math.max(toNumber(course.totalClasses), 1)
  const attendedClasses = Math.min(toNumber(course.attendedClasses), totalClasses)
  const absentClasses = toNumber(course.absentClasses)
  const attendanceWeightPercent = toNumber(course.attendanceWeightPercent)
  const testWeightPercent = toNumber(course.testWeightPercent)
  const attendanceWeight = attendanceWeightPercent / 100
  const testWeight = testWeightPercent / 100
  const testRawScore = toNumber(course.testRawScore)
  const testFullMarks = Math.max(toNumber(course.testFullMarks), 1)
  const passingScore = toNumber(course.passingScore)

  const attendanceMaxScore = 100 * attendanceWeight
  const attendanceScorePerClass = attendanceMaxScore / totalClasses
  const attendanceScore = attendanceScorePerClass * attendedClasses
  const testMaxScore = 100 * testWeight
  const testScoreRate = testRawScore / testFullMarks
  const testScore = testMaxScore * testScoreRate
  const totalScore = attendanceScore + testScore
  const actualAttendanceRate = (attendedClasses / totalClasses) * 100
  const isPassing = totalScore >= passingScore
  const hasWeightWarning = attendanceWeightPercent + testWeightPercent !== 100

  const neededTestContribution = Math.max(passingScore - attendanceScore, 0)
  const requiredTestRawScore =
    testMaxScore === 0 ? Infinity : (neededTestContribution / testMaxScore) * testFullMarks

  const heldClasses = attendedClasses + absentClasses
  const remainingClasses = Math.max(totalClasses - heldClasses, 0)
  let remainingAbsencesToPass = 0

  for (let extraAbsences = 0; extraAbsences <= remainingClasses; extraAbsences += 1) {
    const finalAttendedClasses = attendedClasses + (remainingClasses - extraAbsences)
    const finalAttendanceScore = attendanceScorePerClass * finalAttendedClasses
    const finalTotalScore = finalAttendanceScore + testScore

    if (finalTotalScore >= passingScore) {
      remainingAbsencesToPass = extraAbsences
    }
  }

  return {
    actualAttendanceRate,
    attendanceScorePerClass,
    attendanceScore,
    testScore,
    totalScore,
    isPassing,
    requiredTestRawScore,
    remainingAbsencesToPass,
    remainingClasses,
    hasWeightWarning,
  }
}

function App() {
  const [courses, setCourses] = useState(sampleCourses)
  const [form, setForm] = useState(initialForm)

  const courseSummaries = useMemo(
    () =>
      courses.map((course) => ({
        ...course,
        summary: calculateGrade(course),
      })),
    [courses],
  )

  function updateForm(event) {
    const { name, value, type } = event.target

    setForm((currentForm) => ({
      ...currentForm,
      [name]: type === 'number' ? toNumber(value) : value,
    }))
  }

  function addCourse(event) {
    event.preventDefault()

    if (!form.name.trim()) {
      return
    }

    setCourses((currentCourses) => [
      {
        ...form,
        id: crypto.randomUUID(),
        name: form.name.trim(),
      },
      ...currentCourses,
    ])
    setForm(initialForm)
  }

  function deleteCourse(courseId) {
    const shouldDelete = window.confirm('本当に削除しますか？')

    if (!shouldDelete) {
      return
    }

    setCourses((currentCourses) => currentCourses.filter((course) => course.id !== courseId))
  }

  const hasFormWeightWarning = form.attendanceWeightPercent + form.testWeightPercent !== 100

  return (
    <main className="app">
      <section className="page-header">
        <div>
          <p className="eyebrow">Credit Manager</p>
          <h1>単位管理アプリ</h1>
        </div>
        <p>出席点とテスト点を配点割合から計算し、合格までの状況を確認できます。</p>
      </section>

      <section className="layout">
        <form className="course-form" onSubmit={addCourse}>
          <h2>授業を登録</h2>

          <label className="field field-wide">
            <span>授業名</span>
            <input
              name="name"
              value={form.name}
              onChange={updateForm}
              placeholder="例: 情報科学"
            />
          </label>

          <label className="field">
            <span>全授業回数</span>
            <input name="totalClasses" type="number" min="1" value={form.totalClasses} onChange={updateForm} />
          </label>

          <label className="field">
            <span>出席回数</span>
            <input name="attendedClasses" type="number" min="0" value={form.attendedClasses} onChange={updateForm} />
          </label>

          <label className="field">
            <span>欠席回数</span>
            <input name="absentClasses" type="number" min="0" value={form.absentClasses} onChange={updateForm} />
          </label>

          <label className="field">
            <span>出席配点割合 (%)</span>
            <input
              name="attendanceWeightPercent"
              type="number"
              min="0"
              max="100"
              value={form.attendanceWeightPercent}
              onChange={updateForm}
            />
          </label>

          <label className="field">
            <span>テスト配点割合 (%)</span>
            <input
              name="testWeightPercent"
              type="number"
              min="0"
              max="100"
              value={form.testWeightPercent}
              onChange={updateForm}
            />
          </label>

          <label className="field">
            <span>テスト得点</span>
            <input name="testRawScore" type="number" min="0" value={form.testRawScore} onChange={updateForm} />
          </label>

          <label className="field">
            <span>テスト満点</span>
            <input name="testFullMarks" type="number" min="1" value={form.testFullMarks} onChange={updateForm} />
          </label>

          <label className="field">
            <span>合格点</span>
            <input name="passingScore" type="number" min="0" value={form.passingScore} onChange={updateForm} />
          </label>

          {hasFormWeightWarning && (
            <p className="form-warning field-wide">出席配点割合とテスト配点割合の合計が100%ではありません。</p>
          )}

          <button type="submit">登録する</button>
        </form>

        <section className="course-list">
          <div className="section-title">
            <h2>授業一覧</h2>
            <span>{courses.length}件</span>
          </div>

          {courseSummaries.length === 0 ? (
            <p className="empty">まだ授業が登録されていません。</p>
          ) : (
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>授業名</th>
                    <th>出席点</th>
                    <th>1回あたり</th>
                    <th>テスト点</th>
                    <th>成績</th>
                    <th>合否</th>
                    <th>合格に必要なテスト点</th>
                    <th>あと休める回数</th>
                    <th>操作</th>
                  </tr>
                </thead>
                <tbody>
                  {courseSummaries.map((course) => (
                    <tr key={course.id}>
                      <td>
                        <strong>{course.name}</strong>
                        <span>
                          実際の出席率 {course.summary.actualAttendanceRate.toFixed(1)}% / 残り
                          {course.summary.remainingClasses}回
                        </span>
                        {course.summary.hasWeightWarning && (
                          <span className="inline-warning">配点割合の合計が100%ではありません</span>
                        )}
                      </td>
                      <td>{roundScore(course.summary.attendanceScore)}点</td>
                      <td>{roundScore(course.summary.attendanceScorePerClass)}点</td>
                      <td>{roundScore(course.summary.testScore)}点</td>
                      <td>{roundScore(course.summary.totalScore)}点</td>
                      <td>
                        <span className={`status ${course.summary.isPassing ? 'pass' : 'fail'}`}>
                          {course.summary.isPassing ? '合格' : '不合格'}
                        </span>
                      </td>
                      <td>
                        {Number.isFinite(course.summary.requiredTestRawScore)
                          ? `${roundScore(course.summary.requiredTestRawScore)}点`
                          : '到達不可'}
                      </td>
                      <td>{course.summary.remainingAbsencesToPass}回</td>
                      <td>
                        <button className="delete-button" type="button" onClick={() => deleteCourse(course.id)}>
                          削除
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      </section>
    </main>
  )
}

export default App
