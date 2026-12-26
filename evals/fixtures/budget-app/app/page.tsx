import { db } from "../lib/db";

export default async function Home() {
  const transactions = await db.transaction.findMany({ orderBy: { date: "desc" } });
  return (
    <main>
      <h1>가계부</h1>
      <table>
        <thead>
          <tr><th>날짜</th><th>금액</th><th>분류</th><th>메모</th></tr>
        </thead>
        <tbody>
          {transactions.map((t) => (
            <tr key={t.id}>
              <td>{t.date.toLocaleDateString("ko-KR")}</td>
              <td>{t.amount.toLocaleString("ko-KR")}</td>
              <td>{t.category}</td>
              <td>{t.memo}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </main>
  );
}
