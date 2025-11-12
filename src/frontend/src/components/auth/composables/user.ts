import api from '@/core/api';
import { useQuery } from '@tanstack/vue-query';
import { z } from 'zod';

const TeamMemberSchema = z.object({
  username: z.string(),
  team_captain: z.boolean(),
});
const ListTeamMembersSchema = z.array(TeamMemberSchema);

export type TeamMember = z.infer<typeof TeamMemberSchema>;

export async function listTeamMembers() {
  const { data } = await api.get('/auth/team');
  try {
    let members = ListTeamMembersSchema.parse(data);
    return members;
  } catch (e) {
    console.log(e);
    return {};
  }
}

export function useListTeamMembersQuery() {
  const query = useQuery<TeamMember[], Error>({
    queryKey: ['team'],
    queryFn: listTeamMembers,
  });

  return query;
}
