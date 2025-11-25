import api from '@/core/api';
import { useMe } from '@/core/auth';
import { useMutation, useQuery, useQueryClient } from '@tanstack/vue-query';
import { ref, Ref } from 'vue';
import { z } from 'zod';

const TeamMemberSchema = z.object({
  username: z.string(),
  is_captain: z.boolean(),
});
const ListTeamMembersSchema = z.array(TeamMemberSchema);

export type TeamMember = z.infer<typeof TeamMemberSchema>;

export function useListTeamMembersQuery(teamName: string) {
  const query = useQuery<TeamMember[], Error>({
    queryKey: ['teams-members'],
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
  });

  return query;
}

const TeamSchema = z.object({
  name: z.string(),
});
const ListTeamSchema = z.array(TeamSchema);

export type Team = z.infer<typeof TeamSchema>;

export async function listTeams() {
  const { data } = await api.get('/teams/');
  let byTags: Record<string, Team[]> = {};
  try {
    let teams = ListTeamSchema.parse(data);
    return teams;
  } catch (e) {
    console.log(e);
    return {};
  }
}

export function useListTeamsQuery() {
  const query = useQuery<Record<string, Team[]>, Error>({
    queryKey: ['teams'],
    queryFn: listTeams,
  });

  return query;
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
