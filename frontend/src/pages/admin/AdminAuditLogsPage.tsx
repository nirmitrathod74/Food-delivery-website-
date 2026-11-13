import React, { useEffect, useState } from 'react';
import { FileText, ShieldAlert } from 'lucide-react';
import axiosClient from '../../api/axiosClient';

export const AdminAuditLogsPage: React.FC = () => {
  const [logs, setLogs] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    axiosClient.get('/admin/audit-logs/').then((res) => {
      setLogs(res.data || []);
    }).catch(console.error).finally(() => setLoading(false));
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-heading font-extrabold text-2xl sm:text-3xl text-brand-forest dark:text-white">
          Security & Administrative Audit Trails
        </h1>
        <p className="text-xs text-brand-text-secondary mt-1">
          Chronological record of sensitive actor operations, approvals, and status transitions
        </p>
      </div>

      {loading ? (
        <div className="h-44 rounded-3xl bg-gray-100 dark:bg-dark-card animate-pulse" />
      ) : logs.length > 0 ? (
        <div className="p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border overflow-x-auto shadow-soft">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-brand-border text-brand-text-secondary uppercase tracking-wider pb-3 font-semibold">
                <th className="py-3 px-2">Timestamp</th>
                <th className="py-3 px-2">Actor</th>
                <th className="py-3 px-2">Action</th>
                <th className="py-3 px-2">Resource</th>
                <th className="py-3 px-2">Metadata</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-brand-border/60">
              {logs.map((log) => (
                <tr key={log.id} className="hover:bg-brand-bg/50">
                  <td className="py-3 px-2 text-brand-text-secondary whitespace-nowrap">
                    {new Date(log.created_at).toLocaleString()}
                  </td>
                  <td className="py-3 px-2 font-semibold text-brand-forest dark:text-white">
                    {log.actor_email}
                  </td>
                  <td className="py-3 px-2">
                    <span className="font-mono px-2 py-0.5 rounded bg-brand-mint text-brand-forest text-[11px] font-bold">
                      {log.action}
                    </span>
                  </td>
                  <td className="py-3 px-2 text-brand-text-secondary">
                    {log.resource_type}:{log.resource_id.substring(0, 8)}...
                  </td>
                  <td className="py-3 px-2 font-mono text-[11px] text-brand-text-secondary max-w-xs truncate">
                    {JSON.stringify(log.metadata)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <div className="p-12 text-center rounded-3xl bg-white dark:bg-dark-card border border-brand-border">
          <FileText className="w-12 h-12 text-brand-green mx-auto opacity-30 mb-2" />
          <h3 className="font-heading font-bold text-base">No audit events recorded</h3>
        </div>
      )}
    </div>
  );
};
