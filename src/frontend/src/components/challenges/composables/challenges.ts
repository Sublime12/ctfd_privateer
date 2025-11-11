import api from '@/core/api';
import { useQuery } from '@tanstack/vue-query';
import { z } from 'zod';

const ChallengeSchema = z.object({
  id: z.number(),
  title: z.string(),
  description: z.string(),
  tags: z.array(z.string()),
  points: z.number(),
  flag: z.string(),
  visible: z.boolean(),
  created_at: z.string().nullable().optional(),
  updated_at: z.string().nullable().optional(),
});
const ListChallengeSchema = z.array(ChallengeSchema);

export type Challenge = z.infer<typeof ChallengeSchema>;

export async function listChallenges() {
  const { data } = await api.get('/challenges/');
  console.log('data: ', data);
  return ListChallengeSchema.parse(data);
}

export function useListChallengesQuery() {
  const query = useQuery<Challenge[], Error>({
    queryKey: ['challenges'],
    queryFn: listChallenges,
  });

  return query;
}
