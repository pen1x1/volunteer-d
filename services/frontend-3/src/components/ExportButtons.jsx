import { Button, Space, Tooltip } from 'antd'
import { EXPORT_SUBSCRIPTION_HINT, useExportAccess } from '../hooks/useExportAccess'

const ExportButtons = ({ exporting, onExportPdf, onExportXlsx }) => {
  const { canExport, loading } = useExportAccess()
  const disabled = loading || !canExport

  const pdfButton = (
    <Button onClick={onExportPdf} loading={exporting === 'pdf'} disabled={disabled}>
      PDF
    </Button>
  )

  const xlsxButton = (
    <Button onClick={onExportXlsx} loading={exporting === 'xlsx'} disabled={disabled}>
      Excel
    </Button>
  )

  return (
    <Space wrap>
      {disabled && !loading ? (
        <>
          <Tooltip title={EXPORT_SUBSCRIPTION_HINT}>{pdfButton}</Tooltip>
          <Tooltip title={EXPORT_SUBSCRIPTION_HINT}>{xlsxButton}</Tooltip>
        </>
      ) : (
        <>
          {pdfButton}
          {xlsxButton}
        </>
      )}
    </Space>
  )
}

export default ExportButtons
