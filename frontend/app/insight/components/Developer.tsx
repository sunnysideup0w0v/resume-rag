import { Developer as DeveloperT } from '../page';
import { formatRole } from '../utils/formatRole';

function Developer({ dev, idx }: { dev: DeveloperT; idx: number }) {
  return (
    <div
      key={idx}
      className='flex items-center justify-between rounded-2xl bg-gradient-to-r from-emerald-50 via-sky-50 to-pink-50 px-4 py-3 shadow-sm transition hover:shadow-md'
    >
      <div className='min-w-0'>
        <div className='flex items-center gap-2'>
          <span className='text-sm font-semibold text-gray-900 truncate'>
            {dev.name}
          </span>
          <span className='rounded-full bg-white/70 px-2 py-0.5 text-[10px] text-gray-700'>
            {dev.experience}년차 · {formatRole(dev.role)}
          </span>
        </div>
        <div className='mt-0.5 text-xs text-gray-600 truncate'>
          {(dev.skills || '').split(',').sort().join(', ')}
        </div>
        <div className='mt-0.5 text-[11px] text-gray-500 truncate'>
          📧 {dev.email}
        </div>
      </div>
      {dev.email && (
        <button
          disabled={!dev.email}
          className='ml-3 shrink-0 rounded-xl bg-white px-3 py-1.5 text-xs font-medium text-emerald-700 shadow hover:bg-emerald-100'
          onClick={() => {
            window.location.href = `mailto:${dev.email}?subject=커피챗 요청&body=안녕하세요 ${dev.name}님, 커리어 관련해서 커피챗을 요청드리고 싶습니다.`;
          }}
        >
          ☕ 커피챗 요청
        </button>
      )}
    </div>
  );
}

export default Developer;
