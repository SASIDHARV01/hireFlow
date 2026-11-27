import { test } from 'node:test';
import assert from 'node:assert/strict';
import { dashboardSchema } from '../src/features/dashboard/schemas.ts';
import { formatScore, formatDate, profileLabel } from '../src/features/dashboard/format.ts';

const empty = {
  full_name: 'QA', email: 'qa@example.com', interested_field: null, experience_level: null,
  career_goal: null, daily_learning_minutes: null, onboarding_completed: false,
  profile_completion_percentage: 0, missing_profile_fields: ['career_goal'],
  resume_count: 0, analysis_count: 0, roadmap_count: 0, latest_analysis: null,
  top_skill_gaps: [], active_roadmap: null, roadmap_progress: 0, score_trend: [], recent_activity: [],
};
test('accepts a genuinely empty workspace without fabricating scores', () => {
  const result = dashboardSchema.parse(empty);
  assert.equal(result.latest_analysis, null);
  assert.equal(result.active_roadmap, null);
  assert.deepEqual(result.score_trend, []);
});
test('accepts null scores and genuine zero scores independently', () => {
  const result = dashboardSchema.parse({ ...empty, latest_analysis: { id: 'qa', match_score: null, created_at: '2026-10-01T10:00:00Z' }, score_trend: [{ analysis_id: 'qa', match_score: 0, created_at: '2026-10-01T10:00:00Z' }] });
  assert.equal(result.latest_analysis.match_score, null);
  assert.equal(result.score_trend[0].match_score, 0);
  assert.equal(formatScore(0), '0%');
  assert.equal(formatScore(null), 'Not available');
  assert.equal(formatScore(83.45), '83.5%');
});
test('rejects malformed summaries rather than displaying bogus metrics', () => {
  for (const patch of [{ resume_count: -1 }, { analysis_count: 1.5 }, { roadmap_progress: 101 }, { score_trend: [{ analysis_id: 'qa', match_score: 20, created_at: 'invalid' }] }, { profile_completion_percentage: '100' }]) {
    assert.equal(dashboardSchema.safeParse({ ...empty, ...patch }).success, false);
  }
  const missing = { ...empty }; delete missing.resume_count;
  assert.equal(dashboardSchema.safeParse(missing).success, false);
});
test('dates are consistent across client zones and profile labels stay readable', () => {
  assert.equal(formatDate('2026-10-01T23:00:00'), formatDate('2026-10-01T23:00:00Z'));
  assert.equal(formatDate('invalid'), 'Date unavailable');
  assert.equal(profileLabel('career_goal'), 'Career goal');
  assert.equal(profileLabel('new_field'), 'new field');
});
