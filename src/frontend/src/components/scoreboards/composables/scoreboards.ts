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
      console.log('user points: ', usersPoints);
      return UserPointsListSchema.parse(usersPoints.data);
    },
  });
}
