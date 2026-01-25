export const formatRole = (role: string) => {
  switch (role) {
    case 'frontend':
      return '프론트엔드';
    case 'backend':
      return '백엔드';
    case 'fullstack':
      return '풀스택';
    case 'unity':
      return '유니티';
    default:
      return role;
  }
};
