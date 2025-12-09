<script setup lang="ts">
import { VisXYContainer, VisLine, VisAxis, VisTooltip } from '@unovis/vue';
import { computed, ref, watchEffect } from 'vue';
import { useFetchTimelineScoreboardQuery, UserTimeline } from './composables/scoreboards';
import { Line } from '@unovis/ts';

type Point = UserTimeline['timeline'][number];
type Row = { x: Date; ys: (Point | undefined)[] };

const { data: usersTimeline, isFetching, isError, error } = useFetchTimelineScoreboardQuery();

const timelines = computed(() => {
  if (!usersTimeline.value) {
    return [];
  }
  return usersTimeline.value.map((u) => {
    const lastDate = times.value.at(-1)!;
    const firstDate = times.value.at(0)!;

    const repeatLast: Point = {
      points: u.timeline.at(-1)!.points,
      time: lastDate,
    };
    const repeatFirst: Point = {
      points: 0,
      time: firstDate!,
    };
    // for every timeline, add the last date with the cumulative
    // score so the graph does not go down
    const timeline = [repeatFirst, ...u.timeline, repeatLast];
    const user = {
      user_id: u.user_id,
      username: u.username,
      timeline: timeline,
    };
    return user;
  });
});

const times = computed(() => {
  if (!usersTimeline.value) {
    return [];
  }

  return usersTimeline.value
    .flatMap((user) => user.timeline.map((p) => p.time))
    .toSorted((a, b) => a.getTime() - b.getTime());
});

const data = computed(() => {
  return times.value.map((t) => ({
    x: t,
    ys:
      timelines.value?.map((user) => {
        return user.timeline.find((pt) => pt.time.getTime() === t.getTime());
      }) ?? [],
  }));
});

const xs = (d: Row) => d.x;

const ys = computed(() => {
  if (!timelines.value) {
    return [];
  }
  return timelines.value.map((_, i) => (d: Row) => d.ys[i]?.points);
});

const triggers = {
  [Line.selectors.line]: (d: Row, i: number) => {
    console.log('El: ', d);
    return `${usersTimeline.value?.[i]?.username}`;
  },
};

const xTickFormat = (tick: Date | number) => {
  const date = tick instanceof Date ? tick : new Date(Number(tick));

  return `${date.toLocaleDateString(undefined, {
    month: 'short',
    day: 'numeric',
  })} ${date.getHours().toString().padStart(2, '0')}h`;
};

watchEffect(() => {
  if (isError.value) {
    console.error('Error happened', error.value);
  }
});
</script>
<template>
  <div v-if="isFetching">Chargement des évolutions...</div>
  <div v-else-if="isError">Erreur lors du chargement des évolutions</div>
  <VisXYContainer :data="data" class="chart mb-16" v-else>
    <VisLine
      :data="data"
      :x="xs"
      :y="ys"
      :interpolateMissingData="true"
      :lineWidth="4"
      curveType="linear"
    />
    <VisTooltip :triggers="triggers" />
    <VisAxis type="x" :tickFormat="xTickFormat" />
    <VisAxis type="y" />
  </VisXYContainer>
</template>

<style scoped>
.chart {
  --vis-line-gapfill-stroke-dasharray: none;

  --vis-line-gapfill-stroke-dashoffset: 12;

  --vis-line-gapfill-stroke-opacity: 0.9;
  --vis-line-gapfill-stroke-width: 4;
}
</style>
