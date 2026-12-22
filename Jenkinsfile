pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
        buildDiscarder(logRotator(numToKeepStr: '10'))
    }

    // Consulta Git cada ~5 min. Si tu Jenkins es accesible desde GitHub,
    // podés cambiarlo por un webhook (plugin GitHub) con githubPush().
    triggers {
        pollSCM('H/5 * * * *')
    }

    environment {
        IMAGE       = 'app-tiempo'
        IMAGE_TAG   = "${env.BUILD_NUMBER}"
        DEPLOY_HOST = 'CAMBIAR_POR_IP_O_HOSTNAME_DEL_RHEL'
        DEPLOY_USER = 'deploy'
    }

    stages {

        stage('Lint y tests') {
            steps {
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install --quiet -r requirements-dev.txt
                    flake8 .
                    mkdir -p reports
                    pytest --junitxml=reports/junit.xml
                '''
            }
            post {
                always {
                    junit allowEmptyResults: true, testResults: 'reports/junit.xml'
                }
            }
        }

        stage('Build de la imagen') {
            steps {
                sh '''
                    podman build -t ${IMAGE}:${IMAGE_TAG} .
                    podman save -o ${IMAGE}-${IMAGE_TAG}.tar ${IMAGE}:${IMAGE_TAG}
                '''
            }
        }

        // Solo se despliega desde la rama main
        stage('Deploy a RHEL') {
            when {
                expression { (env.BRANCH_NAME ?: env.GIT_BRANCH ?: '') ==~ /(origin\/)?main/ }
            }
            steps {
                sshagent(credentials: ['rhel-deploy-key']) {
                    sh '''
                        scp -o StrictHostKeyChecking=accept-new \
                            ${IMAGE}-${IMAGE_TAG}.tar \
                            ${DEPLOY_USER}@${DEPLOY_HOST}:/home/${DEPLOY_USER}/

                        # El script del servidor carga la imagen, reinicia el servicio,
                        # valida /health y hace rollback automático si falla.
                        ssh -o StrictHostKeyChecking=accept-new \
                            ${DEPLOY_USER}@${DEPLOY_HOST} \
                            "sudo /usr/local/bin/deploy-app-tiempo /home/${DEPLOY_USER}/${IMAGE}-${IMAGE_TAG}.tar ${IMAGE_TAG}"
                    '''
                }
            }
        }

        // Validación desde afuera: confirma que el puerto/firewall también funcionan
        stage('Validación posterior') {
            when {
                expression { (env.BRANCH_NAME ?: env.GIT_BRANCH ?: '') ==~ /(origin\/)?main/ }
            }
            steps {
                sh 'curl -fsS --retry 5 --retry-delay 3 --retry-connrefused http://${DEPLOY_HOST}:5000/health'
            }
        }
    }

    post {
        success { echo "Despliegue OK: ${IMAGE}:${IMAGE_TAG}" }
        failure { echo 'Pipeline fallido: revisá la etapa en rojo.' }
        always  { sh 'rm -f ${IMAGE}-*.tar || true' }
    }
}
