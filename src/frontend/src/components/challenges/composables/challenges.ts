import api from '@/core/api';
import { useQuery } from '@tanstack/vue-query';
import { z } from 'zod';

const ChallengeSchema = z.object({
  id: z.number(),
  name: z.string(),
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
  let byTags: Record<string, Challenge[]> = {};
  try {
    let challenges = ListChallengeSchema.parse(data);
    for (const chal of challenges) {
      for (const tag of chal.tags) {
        if (!byTags[tag]) {
          byTags[tag] = [];
        }
        byTags[tag].push(chal);
      }
    }

    // Return a new object with tag keys sorted alphabetically (case-insensitive)
    // typed as an indexable record to satisfy TypeScript
    const sortedByTags: Record<string, unknown[]> = {};
    const tags = Object.keys(byTags).sort((a, b) => a.localeCompare(b, undefined, { sensitivity: 'base' }));
    for (const t of tags) {
      // sort challenges within each tag alphabetically by name (case-insensitive)
      const arr = (byTags[t] || []).slice().sort((a, b) =>
        a.name.localeCompare(b.name, undefined, { sensitivity: 'base' }),
      );
      sortedByTags[t] = arr as unknown[];
    }
    return sortedByTags;
  } catch (e) {
    console.log(e);
    return {};
  }
}

export function useListChallengesQuery() {
  const query = useQuery<Challenge[], Error>({
    queryKey: ['challenges'],
    queryFn: listChallenges,
  });

  return query;
}
