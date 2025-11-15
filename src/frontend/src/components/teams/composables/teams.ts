import api from '@/core/api';
import { useMutation, useQuery } from '@tanstack/vue-query';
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
      let members = ListTeamMembersSchema.parse([]);
      console.log('fetch team members ', teamName);
      if (!!teamName) {
        const encodedTeamName = encodeURIComponent(teamName);
        console.log(encodedTeamName);
        const { data } = await api.get(`/teams/${teamName.value}`);
        members = ListTeamMembersSchema.parse(data);
        members.sort((a, b) => {
          if (a.is_captain) {
            return -1;
          } else if (b.is_captain) {
            return 1;
          }
          return a.username.localeCompare(b.username);
        });
      }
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
