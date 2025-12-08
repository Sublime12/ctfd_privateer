import api from '@/core/api';
import { useQuery } from '@tanstack/vue-query';
import z from 'zod';

const UserPointsSchema = z.object({
  id: z.number(),
  username: z.string(),
  affiliation: z.string(),
  total_points: z.number(),
});

const UserPointsListSchema = z.array(UserPointsSchema);
export type UserPoints = z.infer<typeof UserPointsSchema>;

export function useFetchUsersPointsQuery() {
  return useQuery({
    queryKey: ['fetch-users-points'],
    queryFn: async () => {
      const usersPoints = await api.get<UserPoints[]>(`/scoreboards/`);
      return UserPointsListSchema.parse(usersPoints.data);
    },
  });
}

const UserTimelineSchema = z.object({
  user_id: z.number(),
  username: z.string(),
  timeline: z.array(
    z.object({
      time: z.coerce.date(),
      points: z.number(),
    }),
  ),
});

const UserTimelineListSchema = z.array(UserTimelineSchema);

export type UserTimeline = z.infer<typeof UserTimelineSchema>;

export function useFetchTimelineScoreboardQuery() {
  return useQuery({
    queryKey: ['fetch-timeline-scoreboard'],
    queryFn: async () => {
      const usersTimeline = await api.get<UserTimeline[]>(`/scoreboards/timeline`);
      return UserTimelineListSchema.parse(usersTimeline.data);
    },
  });
}

const SummaryScoreboardSchema = z.object({
  summary: z.string(),
});

export type SummaryScoreboard = z.infer<typeof SummaryScoreboardSchema>;

export function useGetOrGenerateSummaryScorbardQuery() {
  return useQuery({
    queryKey: ['get-or-generate-summary-scoreboard'],
    queryFn: async () => {
      const summary = await api.post<SummaryScoreboard>(`/scoreboards/summary`);

      return SummaryScoreboardSchema.parse(summary.data);
    },
  });
}

