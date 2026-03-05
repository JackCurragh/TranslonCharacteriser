process CLASSIFY {
    tag "$file(params.input_tsv).baseName"
    publishDir { params.publish_by_step ? "$params.outdir/classify" : params.outdir }, mode: 'copy', overwrite: true
    conda "$projectDir/envs/base.yml"

    input:
    tuple val(SRC), path(FEATS)
    path INPUT_TSV
    val OUTDIR

    output:
    path 'report.txt' into OUT

    script:
    """
    classify.py \
      --features $FEATS \
      --input $INPUT_TSV \
      --output report.txt
    """
}
