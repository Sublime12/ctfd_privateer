import api from '@/core/api';
import { computed } from 'vue';
import { useMe } from '@/core/auth';
import { useMutation, useQuery, useQueryClient } from '@tanstack/vue-query';
import { z } from 'zod';

const TeamMemberSchema = z.object({
  username: z.string(),
  is_captain: z.boolean(),
});
const ListTeamMembersSchema = z.array(TeamMemberSchema);

export type TeamMember = z.infer<typeof TeamMemberSchema>;

export function useListTeamMembersQuery(teamName: Ref<string | undefined>) {
  const query = useQuery<TeamMember[], Error>({
    queryKey: ['teams-members', teamName],
    queryFn: async () => {
      const { data } = await api.get(`/teams/${teamName.value}`);
      const members = ListTeamMembersSchema.parse(data);
      members.sort((a, b) => {
        if (a.is_captain) {
          return -1;
        } else if (b.is_captain) {
          return 1;
        }
        return a.username.localeCompare(b.username);
      });
      return members;
    },
    enabled: computed(() => !!teamName.value),
  });

  return query;
}

const TeamSchema = z.object({
  name: z.string(),
  member_count: z.number().int(),
});
const ListTeamSchema = z.array(TeamSchema);

export type Team = z.infer<typeof TeamSchema>;

export function useTeamListQuery() {
  return useQuery({
    queryKey: ['teams', 'list'],
    queryFn: async () => {
      const resp = await api.get('/teams/');
      let parsed = ListTeamSchema.parse(resp.data);
      return parsed;
    },
    staleTime: 60_000, // keep cached for 1 minute
    refetchOnWindowFocus: false,
  });
}

export function useJoinTeamMutation() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (teamName: string) => {
      const resp = await api.put(`/teams/${teamName}`);
      return resp.data;
    },
    onSuccess: () => {
      // Refresh the logged-in user so the UI updates
      queryClient.invalidateQueries({ queryKey: ['me'] });
      queryClient.invalidateQueries({ queryKey: ['teams', 'list'] });
    },
  });
}

export function useLeaveTeamMutation() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (teamName: string) => {
      await api.put(`/teams/${teamName}/leave`);
      return null;
    },
    onSuccess: () => {
      // Refresh the logged-in user so the UI updates
      queryClient.invalidateQueries({ queryKey: ['me'] });
      queryClient.invalidateQueries({ queryKey: ['teams', 'list'] });
    },
  });
}

interface kickTeam {
  teamName: string;
  memberName: string;
}

export function useKickFromTeamMutation() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async (payload: kickTeam) => {
      await api.put(`/teams/${payload.teamName}/kick/${payload.memberName}`);
      return null;
    },
    onSuccess: () => {
      // Refresh the logged-in user so the UI updates
      queryClient.invalidateQueries({ queryKey: ['teams', 'list'] });
    },
  });
}

export function useCreateTeamMutation() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationKey: ['create-team'],
    mutationFn: async ({ teamName }: { teamName: string }) => {
      const { data } = await api.post<CreateTeam>('/teams/', {
        team: teamName,
      });

      return true;
    },
    onSuccess: async () => {
      try {
        const userData = await useMe();
        queryClient.setQueryData(['me'], userData);
      } catch (err) {
        console.log('An error occured when refreshing userData post team creation');
        queryClient.invalidateQueries(['me']);
      }
    },
  });
}
