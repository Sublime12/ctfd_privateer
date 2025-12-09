import api from '@/core/api';
import { useMutation, useQuery, useQueryClient } from '@tanstack/vue-query';
import { ref, Ref } from 'vue';
import { z } from 'zod';

const ChallengeSchema = z.object({
  id: z.number(),
  name: z.string(),
  description: z.string(),
  tags: z.array(z.string()),
  points: z.number(),
  flag: z.string().nullable().optional(),
  visible: z.boolean(),
  max_submissions: z.number().nullable().optional(),
  created_at: z.string().nullable().optional(),
  updated_at: z.string().nullable().optional(),
});
const ListChallengeSchema = z.array(ChallengeSchema);

export type Challenge = z.infer<typeof ChallengeSchema>;

export async function challenges() {
  const res = await api.get<Challenge[]>('/challenges/');
  return res.data;
}

export async function listChallenges() {
  const { data } = await api.get('/challenges/');
  let byTags: Record<string, Challenge[]> = {};
  try {
    let challenges = ListChallengeSchema.parse(data);
    for (const chal of challenges) {
      // If a challenge has no tags, group it under 'Other'
      const tagsToUse = chal.tags && chal.tags.length > 0 ? chal.tags : ['Other'];
      for (const tag of tagsToUse) {
        if (!byTags[tag]) {
          byTags[tag] = [];
        }
        byTags[tag].push(chal);
      }
    }

    const sortedByTags: Record<string, Challenge[]> = {};
    const tags = Object.keys(byTags).sort((a, b) =>
      a.localeCompare(b, undefined, { sensitivity: 'base' }),
    );
    for (const t of tags) {
      const arr = (byTags[t] || [])
        .slice()
        .sort((a, b) => a.name.localeCompare(b.name, undefined, { sensitivity: 'base' }));
      sortedByTags[t] = arr as Challenge[];
    }
    return sortedByTags;
  } catch (e: any) {
    // Avoid printing full error objects to console (may contain sensitive data).
    console.error('listChallenges failed:', e?.message ?? e);
    return {};
  }
}

export function useListChallengesQuery() {
  const query = useQuery<Record<string, Challenge[]>, Error>({
    queryKey: ['challenges'],
    queryFn: listChallenges,
  });

  return query;
}

const FlagSchema = z.object({
  is_valid: z.boolean(),
});

type Flag = z.infer<typeof FlagSchema>;

export function useSubmitFlagMutation() {
  return useMutation({
    mutationKey: ['submit-flag'],
    mutationFn: async ({
      flag,
      challengeId: challengeId,
    }: {
      flag: string;
      challengeId: number;
    }) => {
      const { data } = await api.post<SubmissionStatus>(`/submissions/${challengeId}`, {
        flag: flag,
      });

      return SubmissionStatusSchema.parse(data);
    },
  });
}

export function useDeleteChallengeMutation() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationKey: ['delete-challenge'],
    mutationFn: async (challengeId: number) => {
      await api.delete(`/challenges/${challengeId}`);
      return true;
    },
    onSuccess: async () => {
      try {
        const grouped = await listChallenges();
        queryClient.setQueryData(['challenges'], grouped);
      } catch (err) {
        queryClient.invalidateQueries(['challenges']);
      }
    },
  });
}

const SubmissionStatusSchema = z.object({
  challenge_id: z.number(),
  flag: z.string(),
  is_valid: z.boolean(),
  tries_used: z.number().nullable().optional(),
  max_submissions: z.number().nullable().optional(),
});

type SubmissionStatus = z.infer<typeof SubmissionStatusSchema>;

export function useCheckChallengeSolvedQuery(
  challenge: Ref<Challenge>,
  enabled: boolean | Ref<boolean> = true,
) {
  const challengeId = ref(challenge.value.id);
  return useQuery({
    queryKey: ['check-flag', challenge.value.id],
    queryFn: async () => {
      try {
        const { data } = await api.get<SubmissionStatus | null>(`submissions/${challengeId.value}`);
        // If server returns null (no submissions yet) treat as not solved
        if (!data) {
          return {
            challenge_id: challengeId.value,
            flag: '',
            is_valid: false,
            tries_used: null,
            max_submissions: null,
          } as SubmissionStatus;
        }
        return SubmissionStatusSchema.parse(data);
      } catch (e: any) {
        // If unauthorized or not found, return not-solved result
        if (e?.response?.status === 401 || e?.response?.status === 404) {
          return {
            challenge_id: challengeId.value,
            flag: '',
            is_valid: false,
            tries_used: null,
            max_submissions: null,
          } as SubmissionStatus;
        }
        throw e;
      }
    },
    enabled,
  });
}
